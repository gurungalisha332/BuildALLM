# Build-A-LLM

This project follows a language model workflow from text encoding and next-token training through model comparison, instruction tuning examples, source grounding, and offline inference.

## Completed experiments

| Experiment | Result |
|---|---|
| FineWeb extraction and encoding | Extracted 10 documents into a 22,044-character UTF-8 corpus. Verified 4,731 GPT-4o `o200k_base` token IDs and checked the opening text against its decimal byte and binary representations. |
| CPU transformer training | Trained a 303,360-parameter causal transformer for 60.02 seconds and 2,696 updates. Training loss fell from 7.648290 to 0.080638. The final sample reproduced a training passage. See the [submission training report](fineweb_run/TRAINING_REPORT_REDACTED.md) and [loss plot](fineweb_run/loss.png). |
| Checkpoint sampling | The compact vocabulary lacked the token for ` sky`, so `The sky is` yielded no completions. A corpus-derived opening yielded 100 completions. One matched a training passage verbatim. See the [sampling findings](base_vs_assistant.md#saved-local-fineweb-completions). |
| Base versus instruction-tuned models | Completed 12 CPU comparisons between SmolLM2 base Completion mode and Instruct Chat mode, plus four base-model tests on sky colour, few-shot prompting, and prize attribution. See the [browser comparison](base_vs_assistant.md). |
| Supervised fine-tuning data | Prepared three original English OpenAssistant pairs and verified each answer's parent message ID. No fine-tuning was performed. See the [SFT notes](supervised_fine_tuning.md). |
| Hallucinations, thinking, and tools | Espresso answers scored 3/5 without the NIST article and 5/5 with it under the experiment's scoring rule. Instant with and without executed Python each scored 3/3 on the decimal and character checks. Independent decimal arithmetic reproduced the €930.46 profit. See the [Task 6 report](hallucinations_thinking_tools.md). |
| Local inference | Ran Qwen2.5-1.5B-Instruct-GGUF (Q4_K_M) in LM Studio on Windows 11. It answered 2+2 correctly, explained revenue versus profit with Wi-Fi disconnected, and unnecessarily refused to tell a pelican joke. See the [local model report](local_model_experiment.md) and [screenshot](local_model.png). |

## Running the local scripts

From the project directory in PowerShell, with Python 3.13 installed:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe -B .\retailer_profit.py
```

The profit script uses only the Python standard library. The training script needs the original `fineweb_corpus.txt` and checks `fineweb_tokens.txt` against it. The sampler needs `fineweb_corpus.txt` and the trained checkpoint in `fineweb_run/model.pt`. If you have those local files, these commands run the experiments and can replace saved outputs:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 .\train_fineweb.py
.\.venv\Scripts\python.exe -B -X utf8 .\sample_fineweb.py
```

## Submission contents and third-party material

The [submission checklist](SUBMISSION_CHECKLIST.md) maps all seven tasks to the evidence included in Git and lists originals retained locally. The repository includes the numerical training log, loss plot, redacted FineWeb report, OpenAssistant pairs, scripts, and LM Studio screenshot. The FineWeb originals and reversible derivatives, checkpoint, and full generated samples remain in the workspace because they contain or can reproduce source text and contact-like strings. The NIST PDF remains local because it contains credited third-party imagery. The report links to the source article.

- FineWeb declares ODC-By 1.0 for the dataset. Individual scraped pages can carry separate rights and privacy considerations. [FineWeb dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb)
- OpenAssistant OASST1 declares Apache 2.0. Its source message IDs are retained in the [JSON](conversations.json), and a [copy of its license terms](LICENSE-OASST1.txt) accompanies the extract. [OASST1 dataset card](https://huggingface.co/datasets/OpenAssistant/oasst1)
- The upstream Qwen GGUF model card lists Apache 2.0. The model was downloaded through LM Studio for the local experiment. [Qwen model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF)
- The NIST article is linked rather than bundled. Its PDF contains third-party credited imagery. [NIST article](https://www.nist.gov/blogs/taking-measure/enjoy-espresso-you-can-thank-precise-temperature-measurements)

A project-wide license for the original code and documentation has not been selected.

## Evidence available for review

- The training log, loss plot, and sky sampling vocabulary error are included. The redacted FineWeb report records findings from the complete local generation outputs.
- The 12 SmolLM2 comparison runs and four additional browser runs are documented from screenshot summaries. Full transcripts and the underlying screenshots for those runs are absent from this project folder.
- Task 6 contains browser observations and the independent profit verifier. The full browser transcripts and executed browser code are absent. The final amounts for both detailed-calculation runs were not visible in the reviewed screenshots.
- The LM Studio report records the full arithmetic response and the tester-supplied pelican response. The revenue-and-profit response survives as a summary. The PNG is a cropped screenshot of the pelican run, with no full screenshot or chat export for the other two runs in this folder.
