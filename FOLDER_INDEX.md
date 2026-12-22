# NegativeSpace file index

Links to every document. For the code, start with the [README](README.md).

---

## 0. Start here

- **[README.md](README.md)** — What we are building, setup and commands.
- **[CONTRIBUTING.md](CONTRIBUTING.md)** — Team guide: branches, rules and who owns what.
- **[technical/BUILD_PLAN.md](technical/BUILD_PLAN.md)** — What is built, what is next and known limits.
- **`negativespace/`** — The prototype: [engine.py](negativespace/engine.py) (search and answers), [evaluate.py](negativespace/evaluate.py) (scoring), [gate.py](negativespace/gate.py) (verdicts and history), [agent.py](negativespace/agent.py) (the loop), [gemini.py](negativespace/gemini.py), [compare.py](negativespace/compare.py) (DSPy), [page.py](negativespace/page.py) (results page).
- **`tests/`** — Tests for the prototype and for this documentation.
- **`runs/`** — Recorded history of every change tried.

---

## 1. Financial Models & Commercial Runway (`financial_models/`)
*Master financial model, dynamic proforma, cash bridge, and automated validation suite.*

- **[financial_models/NegativeSpace_Master_Financial_and_Operations_Model.xlsx](financial_models/NegativeSpace_Master_Financial_and_Operations_Model.xlsx)** — Master 6-Tab Financial Model:
  1. `Executive_Summary` — Dashboard, KPI cards, tuition clearance scorecard, ARR exit run-rate.
  2. `Assumptions_and_Inputs` — Dynamic FX pegs, 6 pricing tiers, direct COGS, fixed OpEx, conversion rates.
  3. `Cash_Bridge_and_Runway` — Month-by-month cash bridge (Nov 2026–May 2027) proving UOWD Winter tuition clearance (AED 20,224).
  4. `Outreach_Funnel_Economics` — Andy's 50-company pipeline conversion cascade, LTV, and breakeven lead math.
  5. `12_Month_Proforma` — Full-year P&L, customer ramp, gross profit, EBITDA (79.3% net margin).
  6. `Dubai_Grant_Scenario` — USD 150,000 grant: reserves, five-person team split and vesting schedule.
- **[financial_models/README.md](financial_models/README.md)** — Complete methodology, cell references, color-coding legend, and formulas guide.
- **[financial_models/generate_model.py](financial_models/generate_model.py)** — Automated `openpyxl` script generating the entire financial model.
- **[financial_models/verify_model.py](financial_models/verify_model.py)** — Calculates every formula and reports errors; works without Excel.

---

## 2. Outreach, Sales & Customer Discovery (`outreach/`)
*Everything Andy, Aashim, and sales need to execute cold outreach and customer discovery.*

- **[outreach/NegativeSpace_Andy_Outreach_CRM.xlsx](outreach/NegativeSpace_Andy_Outreach_CRM.xlsx)** — Master Excel CRM (3 sheets: **50 verified India-first + Dubai companies**, copy-paste Call/Email/IG DM scripts, and a 7-day KPI tracker with live `=SUM` formulas).
- **[outreach/Andy_Cold_Outreach_Playbook.md](outreach/Andy_Cold_Outreach_Playbook.md)** — Mobile-friendly outreach playbook grouped by Indian tech hubs (Bengaluru/Chennai/Hyderabad, Mumbai/Pune, Delhi NCR, Gujarat/Rajkot) + Dubai/UAE + objection handling scripts.
- **[outreach/create_negativespace_survey.gs](outreach/create_negativespace_survey.gs)** — 1-click Google Apps Script that generates the 15-question Customer Validation Google Form + linked Google Sheet at `script.google.com`.
- **[outreach/NegativeSpace_Validation_Survey_Questions.md](outreach/NegativeSpace_Validation_Survey_Questions.md)** — Full 15 survey questions, pivot interpretation signals (Q10), and community DM templates.
- **[outreach/NegativeSpace_Marketing_Head_Master_Playbook.pdf](outreach/NegativeSpace_Marketing_Head_Master_Playbook.pdf)** & **[outreach/NegativeSpace_Marketing_Head_Master_Playbook.html](outreach/NegativeSpace_Marketing_Head_Master_Playbook.html)** — Comprehensive marketing and positioning guide.

---

## 3. Strategy, Execution & Governance (`strategy/`)
*Master startup plans, timelines, team roster agreements, and competitor teardowns.*

- **[strategy/Competitor_Deep_Dive.md](strategy/Competitor_Deep_Dive.md)** — Analysis of AutoRAG, RAGBuilder, DSPy, LangSmith, Braintrust, Arize, Vectara, LlamaCloud, and Google Vertex AI RAG Engine + answers to potential judge objections.
- **[strategy/Team_Review_and_Roster_Notes.md](strategy/Team_Review_and_Roster_Notes.md)** — Verified 5-member roster (emails, LinkedIn URLs, roles), competition status, and Dec 15 team checkpoint criteria.
- **[strategy/NegativeSpace_Master_Execution_Timeline.pdf](strategy/NegativeSpace_Master_Execution_Timeline.pdf)** & **[strategy/NegativeSpace_Master_Execution_Timeline.docx](strategy/NegativeSpace_Master_Execution_Timeline.docx)** — Timeline written in November 2026, before the Buildathon result. Dates up to November are past.

---

## 4. Official Competition Submissions (`submissions/`)
*Verified submission pitch decks, portal Q&A responses, and reference PDFs.*

- **[submissions/NegativeSpace_Buildathon_Final_Submitted_Deck.pdf](submissions/NegativeSpace_Buildathon_Final_Submitted_Deck.pdf)** — Final 9-slide deck uploaded to Hack2skill (`Stage: idea`).
- **[submissions/NegativeSpace_Buildathon_Application_Answers.pdf](submissions/NegativeSpace_Buildathon_Application_Answers.pdf)** — Final Q0–Q15 answers submitted to Startup Buildathon India 2026.
- **[submissions/NegativeSpace_Buildathon_Portal_Answers.docx](submissions/NegativeSpace_Buildathon_Portal_Answers.docx)** — Word format portal responses.
- **[submissions/NegativeSpace_Startup_Buildathon_2026_Submission.pdf](submissions/NegativeSpace_Startup_Buildathon_2026_Submission.pdf)** & **[submissions/NegativeSpace_Startup_Buildathon_2026_Editable.pptx](submissions/NegativeSpace_Startup_Buildathon_2026_Editable.pptx)** — Complete submission slide deck.
- **[submissions/NegativeSpace_Dubai_Championship_Answers.pdf](submissions/NegativeSpace_Dubai_Championship_Answers.pdf)** — Official answers registered for Create AI Agents Championship (Dubai).
- **[submissions/NegativeSpace_Master_Document_v2_Anubhav.pdf](submissions/NegativeSpace_Master_Document_v2_Anubhav.pdf)** — 27-page foundational negative space master document.
- **[submissions/buildathon_application_kit.md](submissions/buildathon_application_kit.md)** — Complete competition application kit, pitch notes, and organizer correspondence.

---

## 5. Technical Architecture & Engine Specs (`technical/`)
*System architecture, evaluation layers, algorithm design, and core specifications.*

- **[technical/NegativeSpace_v2_Master_Document.md](technical/NegativeSpace_v2_Master_Document.md)** — Core product and algorithmic design spec (source of truth).
- **[technical/india_demo_50q_benchmark.md](technical/india_demo_50q_benchmark.md)** — Human-readable documentation of the 50-question regulatory benchmark.
- **[technical/UAE_CORPUS.md](technical/UAE_CORPUS.md)** — UAE demo corpus: sources, page references, how to run it and open checks.

---

## 6. Datasets & Document Corpus (`data/`)
*Tuning sets, held-out evaluation sets, and test corpus.*

- **[data/india_50q_benchmark.json](data/india_50q_benchmark.json)** — 50 curated FinTech & DPDP questions (Q01–Q25 for tuning; Q26–Q50 held back, 13 for the gate and 12 for the final proof).
- **[data/india_regulatory_docs.json](data/india_regulatory_docs.json)** — Regulatory test corpus JSON.
- **[data/uae_50q_benchmark.json](data/uae_50q_benchmark.json)** — 50 UAE questions (PDPL, Corporate Tax, DIFC, ADGM), same split as the India set. Run with `--corpus uae`.
- **[data/uae_regulatory_docs.json](data/uae_regulatory_docs.json)** — UAE regulatory test corpus JSON (7 documents, one superseded).
- **[data/regulatory_corpus/](data/regulatory_corpus/)** — Source regulatory markdown documents (`DOC-IND-01.md` through `DOC-IND-06.md`).
- **[data/arabic_10q.json](data/arabic_10q.json)** — Ten tuning questions in Arabic. Machine drafts, not yet checked by an Arabic reader.

---

## 7. Archive (`archive/`)
*The first idea, a real-time filter for large companies. Dropped in November 2026. Do not build from these.*

- **[archive/executive_summary.md](archive/executive_summary.md)**
- **[archive/business_strategy.md](archive/business_strategy.md)**
- **[archive/technical_architecture.md](archive/technical_architecture.md)**
- **[archive/risk_assessment.md](archive/risk_assessment.md)**
- **[archive/synthesis_roadmap.md](archive/synthesis_roadmap.md)**
