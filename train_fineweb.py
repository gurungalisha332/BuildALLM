import argparse
import codecs
import re
import time
from pathlib import Path

import tiktoken
import torch
import torch.nn.functional as F
from torch import nn


ROOT = Path(__file__).resolve().parent
TOKENIZER = "o200k_base"
PROMPT = " Don't care about"
SEED = 42
CONTEXT = 64
BATCH_SIZE = 8
WIDTH = 64
LAYERS = 2
HEADS = 4
SAMPLE_TOKENS = 24


class Transformer(nn.Module):
    def __init__(self, vocabulary_size):
        super().__init__()
        self.tokens = nn.Embedding(vocabulary_size, WIDTH)
        self.positions = nn.Embedding(CONTEXT, WIDTH)
        layer = nn.TransformerEncoderLayer(
            d_model=WIDTH,
            nhead=HEADS,
            dim_feedforward=WIDTH * 2,
            dropout=0.0,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.blocks = nn.TransformerEncoder(
            layer, num_layers=LAYERS, norm=nn.LayerNorm(WIDTH),
            enable_nested_tensor=False,
        )
        self.output = nn.Linear(WIDTH, vocabulary_size, bias=False)
        self.register_buffer(
            "causal_mask", torch.ones(CONTEXT, CONTEXT, dtype=torch.bool).triu(1),
            persistent=False,
        )

    def forward(self, token_ids):
        length = token_ids.size(1)
        positions = torch.arange(length, device=token_ids.device)
        hidden = self.tokens(token_ids) + self.positions(positions)
        hidden = self.blocks(hidden, mask=self.causal_mask[:length, :length])
        return self.output(hidden)


def load_tokens(encoding, results):
    corpus = (ROOT / "fineweb_corpus.txt").read_text(encoding="utf-8")
    expected = encoding.encode_ordinary(corpus)
    token_file = ROOT / "fineweb_tokens.txt"
    supplied = None
    try:
        raw = token_file.read_text(encoding="utf-8-sig").strip()
        if re.fullmatch(r"[0-9]+(?:\s*,\s*[0-9]+)*", raw):
            supplied = [int(value) for value in raw.split(",")]
    except (FileNotFoundError, UnicodeDecodeError, ValueError):
        pass

    if supplied == expected:
        return supplied, f"Validated {len(expected)} token IDs against the corpus."

    regenerated = results / "regenerated_tokens.txt"
    regenerated.write_text(", ".join(map(str, expected)), encoding="utf-8")
    return expected, (
        f"Regenerated {len(expected)} token IDs from the corpus. "
        f"Saved to {regenerated.relative_to(ROOT)}."
    )


@torch.inference_mode()
def generate(model, encoding, prompt_ids, external_ids, label, samples):
    model.eval()
    rng = torch.Generator(device="cpu").manual_seed(SEED)
    history = list(prompt_ids)
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    heading = f"\n{label}\n{PROMPT}"
    print(heading, end="", flush=True)
    samples.write(heading)

    for _ in range(SAMPLE_TOKENS):
        context = torch.tensor([history[-CONTEXT:]], dtype=torch.long, device="cpu")
        probabilities = model(context)[0, -1].softmax(dim=-1)
        sampled = torch.multinomial(probabilities, 1, generator=rng).item()
        history.append(sampled)
        token_bytes = encoding.decode_single_token_bytes(external_ids[sampled])
        piece = decoder.decode(token_bytes)
        print(piece, end="", flush=True)
        samples.write(piece)

    tail = decoder.decode(b"", final=True)
    print(tail, flush=True)
    samples.write(tail + "\n")
    samples.flush()


def save_plot(losses, results):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    fig, axis = plt.subplots(figsize=(8, 4))
    axis.plot(range(1, len(losses) + 1), losses)
    axis.set(xlabel="Update", ylabel="Next-token cross-entropy loss")
    fig.tight_layout()
    fig.savefig(results / "loss.png", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Train a small CPU causal transformer.")
    parser.add_argument("--seconds", type=float, default=60.0)
    args = parser.parse_args()
    if not 0 < args.seconds < float("inf"):
        parser.error("--seconds must be a positive, finite number")

    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.manual_seed(SEED)
    encoding = tiktoken.get_encoding(TOKENIZER)
    results = ROOT / "fineweb_run"
    results.mkdir(exist_ok=True)
    ids, validation = load_tokens(encoding, results)
    if len(ids) <= CONTEXT:
        raise ValueError(f"The corpus needs at least {CONTEXT + 1} tokens.")

    external_ids = sorted(set(ids))
    internal_ids = {external: internal for internal, external in enumerate(external_ids)}
    external_prompt = encoding.encode_ordinary(PROMPT)
    if not all(token in internal_ids for token in external_prompt):
        raise ValueError("The fixed prompt contains a token absent from the corpus.")
    prompt_ids = [internal_ids[token] for token in external_prompt]
    device = torch.device("cpu")
    data = torch.tensor([internal_ids[token] for token in ids], device=device)
    offsets = torch.arange(CONTEXT + 1, device=device)
    model = Transformer(len(external_ids)).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)
    losses = []

    with (
        (results / "training.log").open("w", encoding="utf-8") as log,
        (results / "samples.txt").open("w", encoding="utf-8") as samples,
    ):
        for line in (validation, "step | loss | elapsed time | tokens/second"):
            print(line, flush=True)
            print(line, file=log, flush=True)
        generate(model, encoding, prompt_ids, external_ids, "Before training", samples)
        started = time.perf_counter()
        elapsed = 0.0
        while elapsed < args.seconds:
            model.train()
            starts = torch.randint(len(data) - CONTEXT, (BATCH_SIZE,), device=device)
            windows = data[starts[:, None] + offsets]
            logits = model(windows[:, :-1])
            loss = F.cross_entropy(
                logits.flatten(0, 1), windows[:, 1:].reshape(-1),
            )
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()

            losses.append(loss.item())
            step = len(losses)
            elapsed = time.perf_counter() - started
            rate = step * BATCH_SIZE * CONTEXT / elapsed
            line = f"{step} | {losses[-1]:.6f} | {elapsed:.2f} s | {rate:.1f}"
            print(line, flush=True)
            print(line, file=log, flush=True)
            if step % 20 == 0:
                generate(model, encoding, prompt_ids, external_ids, f"Step {step}", samples)
            elapsed = time.perf_counter() - started

        generate(model, encoding, prompt_ids, external_ids, f"End (step {step})", samples)

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "model_config": {
                "context": CONTEXT, "width": WIDTH, "layers": LAYERS, "heads": HEADS,
            },
            "tokenizer": TOKENIZER,
            "external_ids": external_ids,
            "prompt": PROMPT,
            "seed": SEED,
            "step": step,
        },
        results / "model.pt",
    )
    save_plot(losses, results)
    print(f"Saved artifacts to {results.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
