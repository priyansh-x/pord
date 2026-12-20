# Public practice set

This example uses [Sachin-099/hinglish-support-intents-india](https://huggingface.co/datasets/Sachin-099/hinglish-support-intents-india), released under CC BY 4.0 by Sachin Gupta.

The dataset card says every row is synthetic. A person reviewed only a small sample. Use it to exercise pord on labelled English, Hindi, and Hinglish support text. Do not treat a result here as a decision about a real startup's traffic.

The published train, validation, and test splits are kept. Test rows are the held-out set.

The free Gemini Helium quota observed on this key was 20 requests per day, which is too small for a 300-example held-out run. The practice baseline therefore uses `gemini-3.5-flash-lite`, the free model that can score the held-out set. A later paid run can put Helium or another frontier model in `frontier.yaml`.

`candidates.yaml` also lists `Qwen/Qwen2.5-0.5B-Instruct`, `Qwen/Qwen2.5-1.5B-Instruct`, `eulogik/Bharat-Tiny-LLM-v2`, and `sarvamai/sarvam-1`. The Qwen and Bharat models are Apache-2.0. The Bharat model card retracts its earlier token-compression claim. Sarvam-1 is under the Sarvam AI Research License. Commercial use needs written permission from Sarvam AI. The checked-in report records the CPU scores.
