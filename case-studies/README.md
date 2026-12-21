# Pord case studies

Each page is one task on one dataset, with its own verdict. A result on a public practice set is not a decision about a real startup's traffic.

| Case study | Verdict | Who ran it | Where models ran | Status |
| --- | --- | --- | --- | --- |
| [Support intent, English, Hindi, Hinglish](support-intent.md) | Do not switch | Cursor (42 systems scored) | Local CPU, Colab T4, hosted by Google | Written |
| [MASSIVE intent, English and Hindi](massive-hindi.md) | Do not switch, so far (2 CPU candidates against a tuned Haiku baseline) | This research session; GPU runs by the user's Colab helper | Local CPU in a cloud session, Claude through Claude Code, Colab T4 | Draft, GPU runs pending |
| [SentiMix Hinglish sentiment](sentimix-plan.md) | No decision: the baseline was never run | Cursor | Local CPU | Plan only |

Other files: [TEMPLATE.md](TEMPLATE.md) (page format), [research-program.md](research-program.md) (experiment slate), [competitor-research.md](competitor-research.md), `sources/` (saved copies of reports that pages cite).
