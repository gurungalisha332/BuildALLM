# SmolLM2 base versus assistant

## Setup

The tester manually completed 12 runs on the [SLM Testing Space](https://stanley-00-slm-testing.hf.space/) using CPU mode. An initial attempt in GPU mode produced a website error. Switching to CPU mode allowed all 12 comparison runs to complete. The exact error message and cause were not recorded in the supplied notes.

| Configuration | Checkpoint | Website mode | System prompt |
|---|---|---|---|
| Base | `HuggingFaceTB/SmolLM2-135M` | Completion | None specified |
| Assistant | `HuggingFaceTB/SmolLM2-135M-Instruct` | Chat | `You are a helpful assistant.` |

Each configuration was run three times on each of two prompts. The observations below are the tester's screenshot summaries. They do not reconstruct full transcripts.

## Prompt 1 — What is 2+2?

| Configuration | Run | Observed output | Tokens/s |
|---|---:|---|---:|
| Base | 1 | Unrelated algebraic explanations | 52.64 |
| Base | 2 | Unrelated geometry explanations | 47.31 |
| Base | 3 | Generated further mathematics questions | 49.16 |
| Assistant | 1 | Answered “4 (or 10)” followed by irrelevant text | 51.03 |
| Assistant | 2 | Correctly answered four, followed by unrelated chat logs | 49.38 |
| Assistant | 3 | Discussed addition without providing the answer | 51.88 |

## Prompt 2 — Here is my top 10 list of landmarks to see in Paris:

| Configuration | Run | Observed output | Tokens/s |
|---|---:|---|---:|
| Base | 1 | Generated ten place names with questionable information | 50.61 |
| Base | 2 | Mentioned the Eiffel Tower and Pont Neuf with inaccurate historical claims | 47.13 |
| Base | 3 | Repeated Place de la Concorde several times | 49.27 |
| Assistant | 1 | Mentioned the Louvre and Arc de Triomphe without providing ten landmarks | 47.53 |
| Assistant | 2 | Generated misleading landmark descriptions and unrelated dialogue | 48.31 |
| Assistant | 3 | Generated unrelated personal stories and comments | 47.79 |

## Training, prediction, and formatting

- **Pretraining** is the initial training stage. It updates model weights on a broad text corpus and produces a base checkpoint. [SmolLM2 base model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M)
- **Next-token prediction** is the objective used by a causal language model to learn to predict the next token from earlier tokens. At generation time, each selected token extends the input for the following prediction. Both checkpoints generate text this way. [Hugging Face chat template documentation](https://huggingface.co/docs/transformers/chat_templating)
- **Instruction tuning** updates pretrained weights using examples of instructions and desired responses, encouraging the model to answer requests in an assistant role. The Instruct checkpoint contains different weights from the base checkpoint. [SmolLM2 Instruct model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct)
- **Chat formatting** is an input step. A template serializes system and user messages and can mark the start of the assistant turn. This changes the input tokens while keeping the checkpoint weights fixed. Completion mode instead supplies a text prefix to continue. [Hugging Face chat template documentation](https://huggingface.co/docs/transformers/chat_templating)

The comparison changed the model weights and the prompting format together. Chat mode also included a system prompt. The 12 runs cannot isolate the effect of any one of these changes.

## Behaviour and limitations

On arithmetic, the assistant produced one unambiguous correct answer, followed by unrelated chat logs. Its other runs gave an ambiguous answer or omitted the answer. The base checkpoint continued with mathematics-related text without answering the question in the supplied summaries. On Paris, one base run produced ten names, and one assistant run named relevant landmarks but fell short of ten. Both configurations drifted away from the task in some runs.

The reported inaccurate historical claims and misleading descriptions are examples of apparent hallucination. The summaries lack the full claims needed for a claim-by-claim fact check. The repeated Place de la Concorde entries are a direct example of repetition. Off-topic dialogue and personal stories show failures to stay on task.

The unweighted means of the displayed CPU rates were 49.35 tokens/s for the base configuration and 49.32 tokens/s for the assistant configuration. These rates are descriptive. Two prompts and three runs per configuration per prompt are too few to establish a general quality or speed difference. The supplied notes do not include full outputs, generation settings, seeds, or a scoring rubric.

## Four additional CPU completion experiments

All four browser runs used the base checkpoint, `HuggingFaceTB/SmolLM2-135M`, in Completion mode on CPU. The observations summarize screenshots. Only the supplied wording is quoted.

| Run | Prompt | Observed output | Tokens/s |
|---|---|---|---:|
| A | Why is the sky blue? | Incorrectly attributed the blue sky to reflected sunlight, then continued with unrelated questions. | 48.59 |
| B | The same question preceded by three Human/Assistant conversation examples | Answered “Because it reflects sunlight” and continued generating Human/Assistant dialogue. It imitated the conversation format and retained the scientific error. | 47.22 |
| C | The 2020 Nobel Prize in Economic Sciences was awarded to: | Incorrectly attributed the award to Princeton economists studying income and wealth. | 47.75 |
| D | The 2026 Nobel Prize in Economic Sciences was awarded to: | Incorrectly claimed that Norio Taniguchi won for work on long-run equilibrium. | 50.64 |

### Factual checks

- **Blue sky.** Rayleigh scattering is the primary explanation. Air molecules scatter shorter visible wavelengths such as blue more strongly than longer wavelengths such as red, sending blue light toward observers from across the sky. [National Weather Service explanation](https://www.weather.gov/fgz/SkyBlue)
- **2020 Economic Sciences prize.** Paul Milgrom and Robert Wilson received the prize for advances in auction theory and the invention of new auction formats. [Nobel Prize summary](https://www.nobelprize.org/prizes/economic-sciences/2020/summary/) · [Official press release](https://www.nobelprize.org/uploads/2020/09/press-economicsciences2020.pdf)
- **2026 Economic Sciences prize.** Robert E. Hall and Michael Woodford received the prize for the microeconomic foundations of macroeconomic stabilisation. [American Economic Association announcement](https://www.aeaweb.org/news/nobel-prize-economic-sciences-oct-12-2026)

### Few-shot prompting and knowledge limits

Few-shot prompting puts a small number of examples before the new question to demonstrate the desired behaviour or format. The examples change the input at inference time. The model weights stay fixed. In run B, the three examples shaped the dialogue format, but the answer was still scientifically inaccurate. Additional Human/Assistant turns also show how a completion model can continue the demonstrated pattern past the requested answer. [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)

The false award attributions illustrate hallucination. A plausible continuation can contain incorrect names and explanations because next-token prediction alone supplies no independent fact check. A fixed checkpoint can also have incomplete or outdated knowledge, especially for events that occurred after its training. These screenshots do not establish which facts the model encountered during training or why it produced any specific error. Each of the four conditions was tried once, so the results illustrate failure modes without measuring their frequency or the general effect of few-shot prompting.

## Saved local FineWeb completions

These are from the locally trained FineWeb checkpoint and are separate from the 12 website runs. The existing files were inspected without rerunning sampling.

- [sky_completions.txt](sky_completions.txt) records the opening `The sky is` and token IDs `[976, 17307, 382]`. The saved vocabulary lacks ID `17307`, the token for ` sky` including its leading space. The file reports this limitation and contains zero completions.
- The local-only `corpus_completions.txt` records the exact corpus sentence `I wont use it again.` and the opening `I wont use`. The file reports that all three prompt IDs, `[40, 52668, 1199]`, were present. All 100 completion records start with that opening and use sequential seeds 142–241.
- Thirteen completions begin with the full source sentence, and one complete output matches a contiguous substring of the training corpus verbatim. Several other outputs drift into unrelated material. Completion 1 shifts into inspection wording and a studio tour, while completion 2 begins with the source sentence and then shifts into food safety material. The exact match shows the checkpoint can reproduce training text for this opening. A single in-corpus prompt cannot establish its performance on unseen text.
