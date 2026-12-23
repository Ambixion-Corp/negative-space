# NegativeSpace

**Remove Noise. Build Trusted Intelligence.**

NegativeSpace is an agent that improves a company's AI assistant. It tests the assistant on questions about the company's documents, works out why answers fail, tries a settings change, and keeps the change only if held-back questions prove that it helps and breaks nothing.

We are building it for the **Best Youth AI Agent** category of Dubai Chamber's Create AI Agents Championship. The prototype, pitch deck and 3-minute video are due in January 2027.

**Status (20 December 2026):** the loop, version history and results page work offline with no AI model, so the scores so far are not product results. The Gemini, Arabic and DSPy runs need a Gemini key. See [`technical/BUILD_PLAN.md`](technical/BUILD_PLAN.md).

---

## Set up

You need Git, Python 3.12 or newer and, for Gemini or DSPy, [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Ambixion-Corp/negative-space.git
cd negative-space
```

## Run the prototype

Offline mode uses keyword search and quotes the documents; it needs no key.

```bash
python3 -m negativespace tune          # test, diagnose, try fixes, gate them, keep or discard
python3 -m negativespace try top_k=1   # put your own change through the gate
python3 -m negativespace history       # every change and its verdict
python3 -m negativespace rollback 0    # go back to an earlier version
python3 -m negativespace page          # results page at runs/offline/report.html
python3 -m negativespace gaps          # questions the documents cannot answer
python3 -m unittest discover -s tests  # tests
```

With Gemini, put `GEMINI_API_KEY=...` in `.env` (ignored by Git), then add `--gemini`:

```bash
uv run --no-project --env-file .env python -m negativespace --gemini tune
```

Start with `--gemini ask "..."` to check the key works. Each run stops after 300 API calls and waits between calls to stay under 10 a minute; finished calls are cached, so a rerun resumes. Change the limits with `NS_MAX_CALLS` and `NS_REQUESTS_PER_MINUTE`. The DSPy comparison gives DSPy the same documents, model, search, questions and scoring. Run it without `--final` first: that rehearses on the tuning questions. `--final` uses the proof questions and is meant to run once.

```bash
NS_MAX_CALLS=2000 uv run --no-project --env-file .env --with dspy==3.5.1 --with optuna python -m negativespace --gemini compare
```

To let it search the web by itself, ask any question. It finds the sites, reads up to 5 and says whether they agree. Search uses Tavily, which works without a key at a low rate; put a free `TAVILY_API_KEY` in `.env` for more.

```bash
uv run --no-project --env-file .env python -m negativespace --gemini web "What is the standard VAT rate in the UAE?"
```

Many official documents are PDFs. NS skips them unless you add the optional `pypdf` library:

```bash
uv run --no-project --env-file .env --with pypdf==7.4.2 python -m negativespace --gemini web "What is the standard VAT rate in the UAE?"
```

A full Gemini `tune` takes hundreds of calls, so it may need more than one run.

The plan and who does what: [`technical/BUILD_PLAN.md`](technical/BUILD_PLAN.md).

---

## What is where

| Folder | What it holds |
| :--- | :--- |
| `negativespace/` | The prototype's code |
| `tests/` | Tests, which also run on every pull request |
| `data/` | Demo documents, 50 test questions and 10 draft Arabic questions |
| `runs/` | Recorded history of every change the agent tried |
| `technical/` | Master document, build plan and the question set in readable form |
| `strategy/` | Team roster, competitor notes and timeline |
| `outreach/` | Andy's outreach guide and tracker, survey and marketing playbook |
| `financial_models/` | The finance workbook and the scripts that build and check it |
| `submissions/` | What we sent to competitions |
| `archive/` | The first product idea. Kept for reference; do not build from it |

[`FOLDER_INDEX.md`](FOLDER_INDEX.md) links to every document.

## Where to start

Everyone: read the [master document](technical/NegativeSpace_v2_Master_Document.md), the [build plan](technical/BUILD_PLAN.md) and the [team guide](CONTRIBUTING.md).

| Person | Role | Then open |
| :--- | :--- | :--- |
| Aashim | Co-Founder & Product Lead | [`negativespace/agent.py`](negativespace/agent.py) and the [finance guide](financial_models/README.md) |
| Navin | Co-Founder & AI Architect | [The 50 questions](technical/india_demo_50q_benchmark.md) and the [Arabic drafts](data/arabic_10q.json) |
| Andy | Co-Founder & GTM Lead | [Outreach guide](outreach/Andy_Cold_Outreach_Playbook.md) and the [tracker](outreach/NegativeSpace_Andy_Outreach_CRM.xlsx) |
| Purvansh | Co-Founder & Cloud Infrastructure Lead | [`negativespace/page.py`](negativespace/page.py), the results page to host |
| Archit | Core Engineer, Evaluation & AI Systems | [`negativespace/compare.py`](negativespace/compare.py), the DSPy comparison |
