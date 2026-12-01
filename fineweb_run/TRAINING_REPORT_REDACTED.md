# FineWeb evidence for submission

This copy records the verified local measurements and sampling outcomes. Corpus passages, source metadata, reversible encodings, training-time generated text, and the checkpoint remain in the original local evidence.

## Extraction and tokenization

Ten source documents were extracted in order into a continuous UTF-8 corpus of 22,044 characters and 22,141 bytes. The opening through the first sentence matched 133 decimal byte values and 133 eight-bit groups. All 4,731 saved token IDs matched a fresh `o200k_base` encoding in order. The checkpoint vocabulary contained 1,814 unique IDs.

## Training

The Windows 11 run used Python 3.13 and CPU-only PyTorch 2.6.0+cpu. The checkpoint was verified locally in weights-only mode on CPU.

| Metric | Verified value |
|---|---:|
| Final logged elapsed time | 60.02 seconds |
| Optimizer updates | 2,696 |
| Parameters | 303,360 |
| First logged loss | 7.648290 |
| Final logged loss | 0.080638 |
| Mean loss over the first 100 updates | 6.684008 |
| Mean loss over the last 100 updates | 0.102380 |
| Cumulative training throughput | 22,997.8 tokens/s |

Elapsed time includes periodic generation during training. It ends before the final sample and artifact saving. The measured loss is next-token cross-entropy on sampled training batches. The [training log](training.log) and [loss plot](loss.png) are included.

The 136 locally saved snapshots cover the initial model, every 20 updates through step 2,680, and the final model. The same prompt and seed were used throughout. The final continuation appeared in 21 snapshots, first at step 1,900, and matched a contiguous training passage verbatim. This is evidence of memorisation for that prompt. The run did not measure held-out loss or unseen-prompt performance.

## Checkpoint sampling

The [sky prompt result](../sky_completions.txt) records zero completions because the compact vocabulary lacked the token for ` sky`. The corpus-derived prompt had full vocabulary coverage and yielded 100 completions with seeds 142–241. Thirteen began with the full source sentence, and one complete output matched a contiguous corpus passage verbatim. The original completion file contains an unverified phone-like string and remains local.
