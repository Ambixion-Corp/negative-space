# NegativeSpace — Customer & Company Validation Google Form Guide

Use this survey to test real market demand (before spending months building) and capture your first **Free 48-Hour Diagnostic** leads / paying audit clients.

---

## 1. How to Generate the Live Google Form in 15 Seconds

You do **not** have to type any of the 15 questions manually into Google Forms:

1. Open **[script.google.com](https://script.google.com)** while signed in to the Google account where you want the form and responses stored.
2. Click **New project**.
3. Delete any default `myFunction()` code and paste the entire contents of [`create_negativespace_survey.gs`](create_negativespace_survey.gs).
4. Click **Save** (`Ctrl+S`), verify **`createNegativeSpaceSurvey`** is selected in the top toolbar, and click **Run** (approve permissions once when prompted).
5. Look at the **Execution log** at the bottom — it prints 3 links:
   - **Shareable Form URL:** Send this link to startups, SMEs, and AI agencies.
   - **Edit Form URL:** Open to customize theme colors, logo, or wording.
   - **Responses Sheet:** A Google Sheet automatically created and linked to store all answers.

---

## 2. Full List of Questions (For Reference or Live Calls)

### Section 1: About You & Your AI Assistant
1. **Which best describes you / your organization?** *(Multiple choice + Other, Required)*
   - Startup / SME (under 200 employees)
   - AI Agency / Consultancy building assistants for clients
   - Enterprise / Corporate team (200+ employees)
   - Government / Regulated organization
   - Independent Developer / Solo Builder
2. **Where are you primarily based?** *(Multiple choice + Other, Required)*
   - UAE / GCC | India | US / Canada | UK / Europe | Southeast Asia
3. **Are you currently running or building an AI assistant / chatbot on your own documents (e.g., customer support, internal knowledge, HR, policy, legal/tax)?** *(Multiple choice, Required)*
   - Yes — live in production with real users
   - Yes — currently building or testing internally
   - Planning to launch one in the next 3 months
   - No — not running or building one
4. **What stack or tools do you use for your AI assistant today?** *(Checkboxes + Other, Optional)*
   - Google Gemini / Vertex AI | OpenAI / ChatGPT API | Anthropic Claude | Open-source models (Gemma, Llama, Qwen, DeepSeek) | LangChain / LlamaIndex | No-code chatbot builder (Voiceflow, Botpress, CustomGPT, etc.) | Eval / tuning tools (DSPy, LangSmith, Braintrust, Ragas, Arize) | Custom Python / Internal stack | Not sure / No assistant yet

### Section 2: What Breaks in Production
5. **How big of a problem are wrong, outdated, or hallucinated answers in your AI assistant right now?** *(Scale 1–5, Required)*
   - `1 = Not a problem at all` → `5 = Major blocker / Top-3 pain`
6. **How do you currently find out when your AI assistant gives a wrong answer?** *(Checkboxes + Other, Required)*
   - Customers, clients, or employees complain | We manually test random questions ourselves | We run an automated test set / evaluation pipeline | We do not have a reliable way to catch wrong answers yet
7. **Has fixing one prompt, chunking setting, or model ever quietly broken other questions that previously worked (regressions)?** *(Multiple choice, Required)*
   - Yes — happens frequently | Yes — happened once or twice | No — never happened | We do not run regression tests, so we would not know
8. **Roughly how much engineering/team time is spent each month tuning or maintaining the assistant (prompts, chunking, search, updating stale docs)?** *(Multiple choice, Required)*
   - Under 2 hours / month | 2 – 10 hours / month | 10 – 30 hours / month | 30+ hours / month | We have no dedicated ML/search engineer, so we mostly live with the errors

### Section 3: Would You Use NegativeSpace?
> *Context shown on form:* NegativeSpace is a no-code autonomous agent that connects to your AI assistant & documents, builds a test set, diagnoses why answers fail, tests fixes (chunking, search, ranking, prompts, model choice), blocks any change that causes regressions on a locked held-out test set, and produces a Before/After Proof Report.

9. **If NegativeSpace worked as described, how useful would it be for your team or clients?** *(Multiple choice, Required)*
   - Must-have — I would want to try it immediately
   - Very useful — I would test it on a pilot
   - Nice to have — interesting, but probably would not pay
   - Not useful — we prefer free code tools (like DSPy) or tuning in-house
10. **Which offer would you be MOST likely to actually pay for?** *(Multiple choice, Required — Core Product-Wedge Signal)*
    - A no-code optimization tool that connects to and improves our existing AI assistant
    - A hosted, ready-to-use AI assistant where we upload our docs and get guaranteed cited, audited answers
    - A done-for-you one-time audit & optimization fix (rather than a monthly tool)
    - Neither — we would not pay for this
11. **What would be your biggest concern or blocker before using NegativeSpace?** *(Checkboxes + Other, Required)*
    - Data privacy & security of internal company documents
    - Having to move/migrate our assistant onto a new platform
    - Trusting automated changes in production without manual approval
    - Pricing / budget constraints
    - Free tools (DSPy, LangSmith, etc.) already solve this well enough for us
12. **If it measurably improved accuracy with zero regressions and saved 10+ hours/month, what could you realistically pay per assistant?** *(Multiple choice, Required)*
    - $0 — would only use a free / open-source tool | $49 – $99 / month (AED 180 – 365) | $100 – $299 / month (AED 370 – 1,100) | $300 – $999 / month (AED 1,100 – 3,670) | $1,000+ / month (Enterprise or multi-client AI agency)

### Section 4: Optional — Free 48-Hour Accuracy Diagnostic
13. **Would you like a FREE 48-hour Accuracy & Hallucination Diagnostic on your assistant, or a quick 15-min call to shape the product?** *(Multiple choice, Required)*
    - Yes — send me details for the free 48-hour diagnostic | Yes — open to a quick 15-minute discovery call | Just send me the final benchmark report when ready | No thanks
14. **Your Name, Company & Email / WhatsApp** *(Short text, Optional)*
15. **Any other frustration you have with AI assistants/RAG today?** *(Paragraph, Optional)*

---

## 3. How to Read the Results (Dec 15 Hard Validation Gate)

Do **not** optimize for vanity sign-ups. Look closely at these three signals as responses arrive:

| Signal | Threshold / What to Watch | Action / Strategic Decision |
| :--- | :--- | :--- |
| **1. Real Pain Severity (Q5 + Q8)** | Look for teams scoring **Q5 &ge; 4** and either spending **10+ hrs/mo** or having **no dedicated ML/search engineer**. Target **5+ of 10–15** live teams confirming top-3 pain & pilot interest by Dec 15. | If most teams score Q5 &le; 2 or say *"we just prompt-edit occasionally and don't care"*, reconsider whether a standalone optimizer is a vitamin vs. painkiller. |
| **2. Product Wedge / Pivot Signal (Q10 + Q11)** | Compare how many pick:<br>• **(a) No-code optimizer on existing assistant**<br>• **(b) Hosted doc assistant with guaranteed cited answers**<br>• **(c) Done-for-you one-time audit & fix** | • If **(a)** wins AND Q11 highlights *"Having to move/migrate our assistant"*: prioritize **BYO-endpoint adapters** first.<br>• If **(b)** wins: narrow NegativeSpace into a **vertical high-trust UAE/compliance assistant** with the ALM gate built under the hood.<br>• If **(c)** wins: sell **paid optimization sprints (AED 1,500–3,000 / $250–$500)** immediately for cash flow while automating the backend. |
| **3. Honest Pricing Anchor (Q12)** | Check the median non-$0 tier selected across **AI agencies vs. SMEs**. | Anchor pilot pricing inside the tier backed by teams who actually answered **Q9 = Must-have / Pilot** and **Q13 = Yes**. |

---

## 4. Ready-to-Send Outreach Messages to Share the Form

### Message A — For Founders, SMEs & AI Agencies (LinkedIn DM / WhatsApp)
```text
Hey [Name] — saw you're building/running AI assistants for [company / clients].

Quick question: we're researching why document chatbots plateau in accuracy and why fixing one prompt often breaks older answers. Putting together a super short 2-min anonymous survey to see what actually breaks in production for real teams:
[PASTE SHAREABLE FORM URL]

If it helps, there's an optional checkbox at the end where we'll run a free 48-hour accuracy & hallucination check on 20 test questions from your bot so you can see where retrieval/prompts are leaking. Would really appreciate your honest take!
```

### Message B — For Tech / AI Builder Communities (Discord / Slack / WhatsApp Groups)
```text
Quick 2-min poll for anyone running RAG / document AI bots in production:
What's actually breaking for you — chunking, stale docs, hallucinations, or prompt tweaks silently breaking old answers?

Running a short research survey across UAE & India teams before building an automated regression-gated tuner (and benchmarking it against DSPy + default RAG):
[PASTE SHAREABLE FORM URL]

Brutally honest responses ("we just use DSPy / don't pay for tools") help just as much as interest. Happy to share the final benchmark report + run a free 48-hr diagnostic on 20 Q&As for the first 10 teams!
```
