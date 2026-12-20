# NegativeSpace — Master Document (v2)

*Written Nov 10, 2026 by @Anubhav · Status updated Dec 20, 2026*

---

## Executive Summary

NegativeSpace is an AI agent that makes other AI assistants measurably more accurate. It tests them, finds where they fail, fixes the system around the model and proves the improvement, keeping only changes that pass the tests.

**Status (Dec 20, 2026):** A first prototype runs: the test, diagnose, fix and gate loop, with version history, rollback and a results page. It has only run offline, without an AI model. The Gemini, Arabic and DSPy runs are still to come, and no customer interview results are recorded here. Demand, pricing and performance against free tools (especially DSPy) are still hypotheses. Step-by-step status is in [BUILD_PLAN.md](BUILD_PLAN.md).

### Two Competitions, One Product

| Competition | Next Deadline | What We Enter | Prize |
| :--- | :--- | :--- | :--- |
| **Startup Buildathon India 2026** (Google DeepMind and Google Cloud) | Closed. Not shortlisted (18 Nov 2026) | The Optimization Agent built on Gemini and Google Cloud; demo on an Indian assistant | Top 10 teams: USD 10,000 each (5,000 cash + 5,000 credits) |
| **Create AI Agents Championship** (Dubai Chamber of Digital Economy) | Submission **Jan 2027** | The same agent, entered for **Best Youth AI Agent** with Aashim as lead applicant; demo on a UAE business-regulation assistant | Each category winner: USD 150,000 grant |

### Decisions Already Made
* Focus on one product: the **Auto Intelligence Optimization Agent**. The rest of the original platform is later phases or dropped.
* "Trusted" means traceable, grounded and governed. We never claim to decide what is true.
* No crawling of the whole web, and no selling of scraped data.
* ALM survives as the **Verified / Disputed / Wrong** gate on system changes, not as a new model.

### Most Urgent Actions
1. Confirm with the Dubai organisers that all five members are linked as one team in the Youth category.
2. Run the prototype on Gemini, then the Arabic check and the DSPy comparison.
3. Record the results of 10–15 interviews with teams running AI assistants.
4. Prepare the prototype, pitch deck and 3-minute video for the January 2027 submission.

---

## Vision, Mission and Brand

NegativeSpace aims to become the trust layer that makes every AI system measurably reliable. It starts with one agent that tunes AI assistants and proves the result.

| Element | Wording |
| :--- | :--- |
| **Name** | NegativeSpace |
| **Motto** | Remove Noise. Build Trusted Intelligence. |
| **Tagline (pick one)** | "Think Beyond" or "Simply Intelligent". Recommendation: keep the motto as the main line and use one tagline only. |
| **Mission** | Make every AI assistant measurably more accurate, grounded and trustworthy, with proof. |
| **Long-term vision** | The trusted intelligence backbone for the next generation of AI: optimisation, curated knowledge and audit for every production AI system. |

* **What the name means:** Every AI has gaps: places where its knowledge is missing, outdated or uncertain. NegativeSpace finds those empty spaces, removes what should never influence the AI, and fills the gaps with approved, cited sources.
* **Positioning:** We don't build another chatbot or compete with model companies. We make the models people already use more reliable.
* **Pitch line:** *"Every company will run AI assistants. Almost none can tune them. NegativeSpace is the agent that makes any AI assistant measurably better, and proves it."*
* **What changed from the first version:** The original vision promised a full intelligence platform: web crawling, datasets, memory, routing and fine-tuning. That stays as the long-term direction. It is no longer the starting product.

---

## Problem and Customer

Companies running AI assistants on their own documents hit an accuracy wall, and most have no one who can tune them.

**The problem:** Support bots, internal knowledge assistants and policy helpers usually combine a foundation model with the company's documents (retrieval-augmented generation, or RAG). Then four things go wrong:
* **Accuracy stalls:** Answers are often right, but too often wrong, outdated or made up, and nobody knows exactly why.
* **Tuning needs rare skills:** Improving chunking, retrieval, ranking, prompts and model choice is manual trial and error by ML engineers most companies don't have.
* **Fixes break things:** A change that fixes one question quietly breaks others, because there is no regression testing.
* **Everything drifts:** Documents change, models are upgraded and user questions shift, so last month's tuning goes stale.

### Customer Segments

| Segment | Who | Why They Buy |
| :--- | :--- | :--- |
| **Beachhead** | Small and mid-size companies and AI agencies in India and the UAE running RAG assistants, with no dedicated ML or search engineer | Their assistant is "good, not good enough" and no one can fix it |
| **Next** | AI agencies building assistants for many clients | One tool improves every client deployment; proof reports help them sell |
| **Later** | Enterprises and government entities with compliance needs | Audit trails, regression gating and cited answers are compliance requirements |

* **Buyer:** The CTO or head of product.
* **User:** The developer or product owner who maintains the assistant.

### Hypotheses to Validate Before the Main Build
* Teams spend significant engineering time each month tuning assistants.
* At least 5 of 10–15 interviewed teams rank this as a top-3 pain.
* They would pilot an automated tool, and pay for it if it comes with proof.
* The pain is similar in India and the UAE, so one product serves both competitions.

---

## Product: The Optimization Agent

The customer connects an assistant and its sources. The agent then runs a closed loop until the assistant reaches a target score, deploying only changes that pass the gate.

| Step | What the Agent Does |
| :--- | :--- |
| **1. Connect** | Links the assistant (hosted on NegativeSpace or the customer's own endpoint), its documents and its model provider(s). |
| **2. Build test set** | Generates question–answer pairs from the documents, imports real user questions from logs, and has a human approve a sample. Splits them into a tuning set and a held-out set so the agent can't overfit. |
| **3. Baseline** | Measures accuracy, groundedness, citation quality, cost and latency of the current setup. |
| **4. Diagnose** | Classifies each failure: retrieval missed the right passage, ranking buried it, the source was outdated, the context was cut off, the model ignored the context, the wrong tool was called, or the knowledge is missing. |
| **5. Experiment** | Tries targeted fixes for each failure type (list below). |
| **6. Gate (ALM)** | Each change is a candidate lesson: **Verified** if it improves the held-out set with no regressions, **Disputed** if results are mixed (held for more data), **Wrong** if it hurts (discarded and logged). |
| **7. Deploy** | Applies Verified changes with versioning and one-click rollback, and produces a before/after proof report. |
| **8. Monitor** | Re-tests on a schedule and whenever documents or models change; detected drift restarts the loop. |

### What the Agent Can Change
* chunk size and overlap
* embedding model
* hybrid keyword and vector search weighting
* reranker on or off, and its settings
* number of passages retrieved (`top-k`)
* prompt and system instructions
* how context is assembled and its size
* which tools are called, and when
* model choice for each task (quality vs. cost)
* whether to refuse when no source supports an answer

* **Knowledge-gap report:** When a failure is caused by knowledge the assistant simply doesn't have, the agent says so instead of hiding it. It lists the questions users ask that no source answers, and that list tells the customer which documents to add.
* **Where ALM fits:** ALM's Verified / Disputed / Wrong filter and evaluation gate apply to system changes instead of model weights. That makes them provable today. The raw experiments are discarded once the lesson is kept, which is the original ALM idea in a form that works.

---

## Trust Model, Data Protection and Privacy

Trusted means traceable, grounded and governed. NegativeSpace never claims to know what is true; it guarantees that every answer is backed by a source the customer approved, cited, current and tested.

| Guarantee | How It's Enforced |
| :--- | :--- |
| **Grounded** | Answers must be supported by retrieved passages. Claims with no support are flagged or refused. |
| **Cited** | Every answer links to the exact source passage. |
| **Current** | Document versions are tracked. Superseded versions are down-ranked or excluded, and a change triggers a re-test. |
| **Governed** | The customer sets trust tiers for sources, e.g. official regulation above internal FAQ above web search. |
| **Private** | Each customer's data is isolated. Nothing is used across customers without explicit opt-in, and data is deleted on request. |

### Regulation (Legal Review Needed Before Launch)
* **India:** The Digital Personal Data Protection Act and DPDP Rules. The original ALM deck reports the rules were notified on 14 Nov 2025 with an 18-month phase-in; verify.
* **UAE:** The federal Personal Data Protection Law, believed to be Federal Decree-Law No. 45 of 2021; confirm with a lawyer.
* **Dubai competition rule:** Entries must "protect personal, confidential and organizational data and prevent information leakage."

### What We Will Not Do
* Crawl the whole web or resell scraped content.
* Claim to filter "misinformation" or call facts "verified" in an absolute sense.
* Train on one customer's data to benefit another without explicit opt-in.
* Present system optimisation as model training. The dashboard says "Optimizing the system", not "Training".

---

## Product Surfaces: Spaces, API, Modes and Dashboard

Everything a customer does happens inside a **Space**: one assistant, together with its sources, model settings, test set, optimisation history and proof reports.

**User journey:** Create a Space → connect a model and sources → switch on AI mode → the agent optimises → review the proof report → use the Space in-app, or generate an API key to use it anywhere.

| Mode | For Whom | What It Does | Phase |
| :--- | :--- | :--- | :--- |
| **Optimize mode (core)** | Anyone with an assistant | The Optimization Agent tunes the system around the model. No model training. | 1 |
| **Hosted runtime + API** | Teams that want us to run the assistant | One `ns_live_...` key per Space. Retrieval, memory, citations and model routing sit behind one endpoint; models switch in the dashboard without code changes. | 1 (basic), 2 (full) |
| **Bring-your-own endpoint** | Teams with an existing stack | Black-box testing and recommendations through adapters for LangChain, LlamaIndex or a custom HTTP endpoint | 2 |
| **Knowledge packs** | Assistants in regulated domains | Curated, versioned, cited knowledge bases: UAE business regulation first, Indian-language and Indian regulation next | 2 |
| **Custom model mode** | Companies with their own model | Turns Verified lessons and approved test data into fine-tuning sets, runs the fine-tuning, re-tests and gates the result | 3 |

### How an API Request Flows
1. Authenticate the API key and identify the Space.
2. Retrieve conversation memory.
3. Search the connected sources and rank them by trust tier.
4. Assemble and trim the context.
5. Send the request to the selected model.
6. Return the answer with citations, and log it for monitoring.

### Dashboard: Honest Metrics
There is no single "Intelligence Score". Each metric is shown on the customer's own held-out test set, with the sample size and the change since the baseline. The status line reads *"Optimizing retrieval"*, *"Testing news queries"* and so on, never *"Training"*.

---

## Technical Architecture

This is the target design. Today's prototype is plain Python on one computer, with none of the Google Cloud services connected. NegativeSpace is designed for Gemini and Google Cloud, and keeps adapters so it can also optimise assistants running on other models.

| Component | Job | Build On (Google Stack) |
| :--- | :--- | :--- |
| **Agent orchestrator** | Plans the loop, calls tools, decides the next experiment | Gemini, via Google's Agent Development Kit (ADK) or a plain tool-use loop |
| **Test-set builder** | Generates and imports test questions; sends a sample for human approval | Gemini |
| **Evaluator (judge)** | Scores answers for correctness, groundedness and citation quality | Gemini as judge, calibrated against human labels |
| **Experiment runner** | Runs many configuration variants cheaply and in parallel | Gemma for cheap runs; Cloud Run jobs |
| **Gate** | Applies the Verified / Disputed / Wrong rules on the held-out set; detects regressions | Our own code (the core IP) |
| **Retrieval runtime** | Chunking, embeddings, hybrid search, reranking | Gemini embeddings; Vertex AI Vector Search |
| **Space store** | Configs, versions, rollback, API keys | Firestore; Secret Manager |
| **Logs and metrics** | Every test run and query, for the dashboard and proof reports | BigQuery |
| **Documents** | Source files and versions | Cloud Storage |
| **Monitor** | Scheduled re-tests; re-tests triggered when documents change | Cloud Scheduler; Pub/Sub |
| **API and dashboard** | `ns_live_` endpoint and web app | Cloud Run |
| **Model adapters** | Optimise assistants on OpenAI, Anthropic or open models too | A provider-neutral interface (phase 2) |

### Design Rules
* Every change is versioned, and every deployed configuration can be rolled back in one click.
* The held-out test set is never used for tuning.
* Each optimisation run has a budget cap, and runs stop early when gains level off.
* Customer data stays in that customer's own partition.

### Original 2-Day Buildathon Scope
Written for the November event, which we did not attend. Current steps are in [BUILD_PLAN.md](BUILD_PLAN.md).
1. A hosted Space with retrieval on a small document set.
2. A test set of about 50 questions, prepared in advance if the rules allow.
3. Three kinds of fix: chunk size, `top-k`, and the prompt.
4. The Verified / Wrong gate with a regression check.
5. A before/after view on the dashboard.
