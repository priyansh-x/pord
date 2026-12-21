# Open-model candidate example

This folder shows a `candidates.yaml` for a real open model. It is a documented example, not a scored run and not a pilot.

Do not treat these files as a quality result. This repository change does not download the models and does not call the endpoint.

## Local Hugging Face model

`smollm-local` uses `provider: local_hf`. The weights load on the machine that runs `pord candidates`. The task text stays on that machine. The licence recorded here is Apache-2.0. Confirm the model card before a commercial switch.

This path needs the optional train packages:

```bash
python3 -m pip install -e ".[train]"
```

## OpenAI-compatible endpoint

`qwen-endpoint` uses `provider: openai_compatible`. Start a local server that speaks `/v1/chat/completions`, for example vLLM, then point `base_url` at that server. The task text goes to that endpoint. If the server is on the startup's machine, the text stays there. If the URL is a hosted provider, the text leaves the machine.

The licence recorded here is Apache-2.0 for `Qwen/Qwen3-4B`. Confirm the model card before a commercial switch.

`hosting: self_hosted` makes the decision cost use the default GPU table until a measured serving cost or a serving quote is recorded.

## How to use the file

Copy `candidates.yaml` into the pilot project and edit the model ids, licence, and `base_url` to the models the startup will actually run. Then:

```bash
pord candidates --task support-intent --config candidates.yaml
```

Say where each run happened: local, a Colab or Kaggle GPU, or hosted by a provider.
