import re
from collections import Counter

import tiktoken
import torch

from train_fineweb import CONTEXT, HEADS, LAYERS, ROOT, WIDTH, Transformer


COUNT = 100
NEW_TOKENS = 24
FIRST_SEED = 42


def choose_corpus_sentence(corpus, encoding, compact_ids):
    candidates = []
    for match in re.finditer(r"(?:^|(?<=[.!?])\s+)([A-Z][^.!?]*[.!?])", corpus):
        sentence = match.group(1)
        if not 20 <= len(sentence) <= 120:
            continue
        words = list(re.finditer(r"[A-Za-z]+(?:['’][A-Za-z]+)?", sentence))
        if not 4 <= len(words) <= 18:
            continue
        candidates.append((sentence, words))

    for word_count in (3, 2):
        openings = [
            (sentence, sentence[:words[word_count - 1].end()])
            for sentence, words in candidates
        ]
        counts = Counter(beginning.casefold() for _, beginning in openings)
        openings.sort(key=lambda pair: (-counts[pair[1].casefold()], len(pair[0])))
        for sentence, beginning in openings:
            ids = encoding.encode_ordinary(beginning)
            if all(token_id in compact_ids for token_id in ids):
                return sentence, beginning
    raise ValueError("No short corpus sentence has a usable two- or three-word opening.")


@torch.inference_mode()
def complete(model, encoding, vocabulary, prompt_ids, seed):
    rng = torch.Generator(device="cpu").manual_seed(seed)
    history = list(prompt_ids)
    suffix = bytearray()
    for _ in range(NEW_TOKENS):
        inputs = torch.tensor([history[-CONTEXT:]], dtype=torch.long, device="cpu")
        probabilities = model(inputs)[0, -1].softmax(dim=-1)
        next_id = torch.multinomial(probabilities, 1, generator=rng).item()
        history.append(next_id)
        suffix.extend(encoding.decode_single_token_bytes(vocabulary[next_id]))
    return suffix.decode("utf-8", errors="replace")


def write_completions(path, model, encoding, vocabulary, compact_ids, beginning,
                      first_seed, sentence=None):
    prompt_ids = encoding.encode_ordinary(beginning)
    missing = list(dict.fromkeys(token_id for token_id in prompt_ids
                                if token_id not in compact_ids))
    with path.open("w", encoding="utf-8") as output:
        if sentence is not None:
            print(f"Corpus sentence: {sentence}", file=output)
        print(f"Beginning: {beginning}", file=output)
        print(f"Prompt token IDs: {prompt_ids}", file=output)
        if missing:
            details = ", ".join(
                f"{token_id} ({encoding.decode_single_token_bytes(token_id)!r})"
                for token_id in missing
            )
            message = (
                f"Cannot generate completions for {beginning!r}. "
                f"Prompt tokens absent from the checkpoint vocabulary: {details}."
            )
            print(message, file=output)
            print(message, flush=True)
            return

        print("All prompt tokens are present in the checkpoint vocabulary.", file=output)
        internal_prompt = [compact_ids[token_id] for token_id in prompt_ids]
        for number in range(1, COUNT + 1):
            seed = first_seed + number - 1
            suffix = complete(model, encoding, vocabulary, internal_prompt, seed)
            print(f"\nCompletion {number} (seed {seed})", file=output)
            print(beginning + suffix, file=output)
    print(f"Saved {COUNT} completions to {path.name}.", flush=True)


def main():
    torch.set_num_threads(2)
    checkpoint = torch.load(
        ROOT / "fineweb_run" / "model.pt", map_location="cpu", weights_only=True,
    )
    expected_config = {"context": CONTEXT, "width": WIDTH, "layers": LAYERS, "heads": HEADS}
    if checkpoint["model_config"] != expected_config:
        raise ValueError("The checkpoint architecture differs from train_fineweb.py.")

    encoding = tiktoken.get_encoding(checkpoint["tokenizer"])
    vocabulary = checkpoint["external_ids"]
    compact_ids = {external: internal for internal, external in enumerate(vocabulary)}
    model = Transformer(len(vocabulary)).cpu()
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    write_completions(
        ROOT / "sky_completions.txt", model, encoding, vocabulary, compact_ids,
        "The sky is", FIRST_SEED,
    )
    corpus = (ROOT / "fineweb_corpus.txt").read_text(encoding="utf-8")
    sentence, beginning = choose_corpus_sentence(corpus, encoding, compact_ids)
    write_completions(
        ROOT / "corpus_completions.txt", model, encoding, vocabulary, compact_ids,
        beginning, FIRST_SEED + COUNT, sentence=sentence,
    )


if __name__ == "__main__":
    main()
