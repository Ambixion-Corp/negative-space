# NegativeSpace — Deep Competitive Landscape & Judge Q&A

**Core Positioning:** Every individual component of NegativeSpace already exists. Our edge must be **zero-code + retrieval-aware + the ALM zero-regression gate + reproducible before/after proof**.

---

## 1. The 4-Quadrant Market Map

| Quadrant | Who Lives Here | What They Do | Where NegativeSpace Wins / Stops |
| :--- | :--- | :--- | :--- |
| **1. Code-First Auto-Tuners** | **DSPy** (Stanford NLP), **AutoRAG** (Marker-Inc), **RAGBuilder** (Tonic.ai) | Automate prompt compilation (`MIPROv2`) or combinatorial RAG sweeps over chunking, embeddings, rerankers via Python / YAML. | Require Python/ML engineers to configure, integrate, and maintain; **AutoRAG/RAGBuilder** emit configs without continuous hosting or a strict held-out zero-regression gate; **DSPy** focuses on prompts/signatures rather than full ingestion & stale-doc lifecycle. |
| **2. Observability & Evaluation ("The Monitors")** | **LangSmith**, **Braintrust**, **Arize Phoenix**, **Galileo**, **Ragas**, **TruLens**, **Promptfoo** | Trace production queries, run LLM-as-judge scoring, flag hallucinations, and show CI/CD regression dashboards. | **They measure the fire; they do not put it out.** Human engineers still have to diagnose why retrieval failed and spend days manually tweaking chunks/prompts. |
| **3. Managed "Black-Box" RAG** | **Vectara**, **LlamaCloud**, **Mem0** | Host ingestion, parsing (`LlamaParse`), vector retrieval, or chat memory behind a fixed API. | Opinionated black-box defaults. They do not automatically run combinatorial tuning + regression-gated promotion against *your* custom evaluation set. |
| **4. Cloud Provider Primitives (Platform Risk)** | **Google Vertex AI RAG Engine + Gen AI Evaluation Service**, **AWS Bedrock KBs**, **Azure AI Search** | Provide chunking options (`256/512/1024`), hybrid search, Ranking API, embedding tuning, and `auto-rag-eval` scripts. | Cloud providers ship **Lego bricks** for DevOps/ML engineers—not an autonomous, no-code, model-neutral agent that an SME founder or agency ops manager can click once and trust. |

---

## 2. The 4 Hard Questions Judges & Investors Will Ask

1. **"Why not just use DSPy?"**
   > DSPy is great for ML engineers writing Python signatures and prompt optimizers. It does not manage PDF chunking, hybrid retrieval indexing, stale circular overrides, or hosted 1-click rollback for non-engineers. We benchmark head-to-head against DSPy on the exact same locked held-out test set—and if DSPy matches us with similar effort, we narrow to a vertical audited agent rather than pretending otherwise.
2. **"Why won't LangSmith or Braintrust kill you?"**
   > Observability platforms tell you *that* your assistant failed; your team still has to diagnose root causes and manually fix them. NegativeSpace closes the loop automatically across 7 failure modes and ships only held-out `VERIFIED` fixes.
3. **"How are AutoRAG and RAGBuilder different?"**
   > They are developer scripts/tools that run a grid search and output a YAML/Python file. NegativeSpace adds three production layers: (1) an isolated **ALM Gate** blocking regressions on unseen held-out questions, (2) a **Knowledge-Gap Report** listing questions no document covers (so the bot doesn't hallucinate to chase accuracy), and (3) continuous drift monitoring & versioned audit trails for regulated industries.
4. **"What stops Google Vertex AI from building this?"**
   > Google ships enterprise primitives for developers; NegativeSpace builds the applied no-code optimization & governance workflow on top of Vertex AI while remaining **model-neutral** so customers can benchmark Gemini against Gemma or third-party models without vendor lock-in.
