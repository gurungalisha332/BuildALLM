# Task 5 — Supervised fine-tuning

Supervised fine-tuning (SFT) starts from a pretrained model and updates its weights using examples of prompts paired with desired responses. The goal is to make the model more likely to produce answers that follow instructions and fit the expected format. In a common setup for causal language models, the prompt and answer both provide context, and the training loss is computed on the answer tokens.

Pretraining also uses next-token prediction in causal language models, typically across a broad text corpus. It learns general language patterns and builds the base checkpoint. SFT uses a more targeted dataset, where the desired response provides supervision for a particular request. For example, a pretraining document might contain a passage about telescopes, while an SFT example pairs a question about starting astrophotography with a direct reply.

## Dataset and verification

[conversations.json](conversations.json) contains exactly three English-language pairs from the official OpenAssistant OASST1 training split. Each question has the dataset role `prompter`, each answer has the role `assistant`, and both rows have `lang = en`. Each answer's `parent_id` exactly matches its question's `message_id`. The file records both message IDs, the parent ID, and the original row indices. JSON parsing and exact text comparisons against the source rows verified that wording, punctuation, and line breaks were preserved. [Official OpenAssistant OASST1 dataset](https://huggingface.co/datasets/OpenAssistant/oasst1)

These are examples of the data structure used for SFT. A verified reply link establishes provenance, while answer accuracy and suitability for training require separate review. This task prepared and validated the examples only.
