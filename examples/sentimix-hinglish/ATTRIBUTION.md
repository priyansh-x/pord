# SentiMix Hinglish

This example uses the Hinglish tweets from SemEval-2020 Task 9, *Sentiment Analysis of Code-Mixed Tweets*.

- Dataset: [Zenodo 10.5281/zenodo.3974927](https://doi.org/10.5281/zenodo.3974927)
- Paper: Patwa, Aguilar, Kar, Pandey, PYKL, Gambäck, Chakraborty, Solorio, and Das. SemEval-2020 Task 9. [ACL Anthology](https://aclanthology.org/2020.semeval-1.100/)
- Licence: Creative Commons Attribution 4.0 International

The tweets are real public posts. Each kept tweet was labelled by people, and a tweet was kept in the release only when two annotators agreed. The labels are positive, negative, and neutral. Word-level language tags mark Hindi, English, and other tokens.

`fetch.py` downloads the official zip and checks its MD5. It joins each tweet's tokens, replaces `@handles` with `@user`, and writes `data/logs.jsonl` and `data/labels.csv`. Those files stay out of git.

The published train, validation, and test splits are kept. Test tweets are the held-out set. A train or validation tweet is dropped when pord's near-duplicate check finds the same text in a later split. The dropped ids are written to `data/dropped.json`.

The planned baseline is `gemini-3.5-flash-lite`, a free-tier stand-in for a frontier model, costed at the paid-tier list price in `prices/default.yaml`. The free tier allows 500 requests per day for that model, and the daily quota resets at midnight Pacific time. A finished report needs the full held-out baseline.

This is a public research set of tweets. It is not a startup's support logs, and a result here is not a decision about a company's own traffic.
