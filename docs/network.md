# Network calls

Pord sends no telemetry.

It uses the network only when you configure one of these:

- An `openai_compatible` candidate, which sends the task input to the `base_url` in the candidate config.
- A judge with an `openai_compatible` provider, which sends the input, the candidate output, and the rubric to the judge `base_url`.
- Model downloads during `pord train`, when the training packages fetch the base model.

`pord offline on` refuses candidate and judge calls. Local rule candidates, recorded baseline scoring, review, redaction, and the local proxy do not need the network.

API keys are read from environment variables named in the config, or from `.pord-secrets` or `.env` in the project folder. Those files are excluded from git.
