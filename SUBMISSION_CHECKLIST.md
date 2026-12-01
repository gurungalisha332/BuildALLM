# Build-A-LLM submission checklist

## Seven assignment tasks

| Task | Completed work | Evidence in the submission |
|---|---|---|
| 1. FineWeb extraction and encoding | Extracted ten documents, verified 4,731 token IDs, and compared the first sentence with its decimal and binary encodings. | [Redacted FineWeb report](fineweb_run/TRAINING_REPORT_REDACTED.md) |
| 2. CPU training | Trained the tiny causal transformer, verified the log and checkpoint, and recorded memorisation and evaluation limits. | [Training script](train_fineweb.py), [dependencies](requirements.txt), [training log](fineweb_run/training.log), [loss plot](fineweb_run/loss.png), [redacted training report](fineweb_run/TRAINING_REPORT_REDACTED.md) |
| 3. Checkpoint sampling | Checked vocabulary coverage, recorded the sky prompt failure, and inspected 100 corpus-prompt completions. | [Sampling script](sample_fineweb.py), [sky prompt output](sky_completions.txt), [redacted sampling results](fineweb_run/TRAINING_REPORT_REDACTED.md#checkpoint-sampling) |
| 4. Base and assistant comparison | Documented 12 SmolLM2 comparison runs, four additional base-model runs, and the CPU workaround. | [Comparison report](base_vs_assistant.md) |
| 5. Supervised fine-tuning data | Prepared three original OpenAssistant pairs and verified direct reply IDs. The task covered data preparation. | [SFT report](supervised_fine_tuning.md), [pairs and source IDs](conversations.json), [Apache 2.0 terms](LICENSE-OASST1.txt) |
| 6. Hallucinations, thinking, and tools | Compared sourced and unsourced answers, recorded browser tool-use and thinking runs, and independently verified the retailer calculation. | [Task 6 report](hallucinations_thinking_tools.md), [profit verifier](retailer_profit.py) |
| 7. Local inference | Recorded the LM Studio setup, correct arithmetic response, offline revenue-and-profit explanation, and pelican-joke refusal. | [Local model report](local_model_experiment.md), [screenshot](local_model.png) |

## Missing full browser outputs

- **Task 4.** The 12 comparison runs and four additional browser runs are documented from screenshot summaries. The full transcripts and their screenshots are absent from this project folder.
- **Task 6.** The browser observations are documented from the supplied results and screenshot review. Complete transcripts and the exact code executed in the browser are unavailable here. The final amounts for both detailed-calculation modes were not visible. The included profit verifier is a separate local calculation.
- **Task 7.** The arithmetic and pelican responses were supplied as full text. The revenue-and-profit response survives as a summary. The available pelican screenshot is cropped. A full chat export and screenshots for the other two runs are unavailable here.

## Original evidence retained locally

| Files | Reason for exclusion from Git history |
|---|---|
| `fineweb_sample.json`, `fineweb_corpus.txt` | Scraped text and source metadata contain contact-like data. The observed phone numbers in the corpus are health department contacts. The dataset's ODC-By 1.0 terms do not resolve rights in every underlying web page. |
| `fineweb_bits.txt`, `fineweb_bytes.txt`, `fineweb_tokens.txt`, and `fineweb_run/regenerated_tokens.txt` if produced | Reversible encodings of the opening passage or full corpus. |
| `corpus_completions.txt`, `fineweb_run/samples.txt`, `fineweb_run/model.pt`, `fineweb_run/TRAINING_REPORT.md` | The generated text or checkpoint can reproduce corpus passages. A generated completion also contains an unverified phone-like string. The redacted evidence records the findings without reproducing the generated passages. |
| `reference_article.pdf` | Downloaded reference containing third-party credited imagery. The report cites the original NIST article. |
| `.venv/`, downloaded LM Studio model weights | Reinstallable environment and separately distributed model files. |

The three OpenAssistant pairs retain public source message IDs for provenance and include Apache 2.0 license terms. The apparent email match in the JSON is a Flask decorator in an answer. The submission includes the local LM Studio screenshot and numerical loss plot, which were checked for incidental identifying information and image metadata. A repository containing only the submission files cannot recreate the original FineWeb training or checkpoint sampling runs without those local inputs. If the lecturer requires the complete raw evidence, arrange a separate review method before sharing it.
