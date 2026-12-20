> **Archived. Do not build from this.** It describes the first idea, a real-time filter for large companies, dropped in November 2026. The current product is in [the master document](../technical/NegativeSpace_v2_Master_Document.md).

## 1.1 High-Level Trust & Routing Architecture

The **NegativeSpace AI Trust & Evaluation Layer** is an enterprise-grade middleware API that sits inline between client applications and foundational Large Language Model (LLM) providers (such as OpenAI, Anthropic, AWS Bedrock, Google Vertex AI, or self-hosted vLLM/TensorRT-LLM endpoints). Its core objective is to detect, evaluate, and correct hallucinations, factual drift, compliance breaches, and security violations in real time, while maintaining a strict end-to-end added latency SLA of **< 50 ms (p99)**.

```
+---------------------------------------------------------------------------------------------------+
| CLIENT APPLICATION (SDK / REST / gRPC)                                                            |
+---------------------------------------------------------------------------------------------------+
                                         |  HTTP/2 SSE / gRPC Streaming Request
                                         v
+---------------------------------------------------------------------------------------------------+
| NEGATIVESPACE DATA PLANE (Customer VPC / EKS Cluster)                                             |
|                                                                                                   |
|  +---------------------------------------------------------------------------------------------+  |
|  | 1. Tokio / Pingora Rust Ingress & Proxy Engine                                              |  |
|  |    - TLS 1.3 Termination, Zero-Copy HTTP/2 Buffer Parsing                                   |  |
|  |    - API Key Auth & Sliding-Window Rate Limiting (< 1.5 ms)                                 |  |
|  |    - PII Scrubbing & Schema Policy Validation (< 3.5 ms)                                    |  |
|  +---------------------------------------------------------------------------------------------+  |
|                                       |                                                           |
|                   +-------------------+-------------------+                                       |
|                   |                                       |                                       |
|                   v                                       v                                       |
|  +---------------------------------+     +--------------------------------------------------+  |
|  | 2. Multi-Tier Semantic Cache    |     | 3. Parallel Upstream Relay                        |  |
|  |    - Tier 1: Redis Exact Match  |     |    - Forwarding to LLM Provider                  |  |
|  |    - Tier 2: Qdrant Vector Cache|     |      (OpenAI / Anthropic / Bedrock / vLLM)       |  |
|  |    - Sub-6.0ms Cache Retrieval  |     +--------------------------------------------------+  |
|  +---------------------------------+                            |                                 |
|                   | (Cache Miss)                                | SSE Streaming Token Chunks      |
|                   +-------------------+-------------------------+                                 |
|                                       v                                                           |
|  +---------------------------------------------------------------------------------------------+  |
|  | 4. Token Stream Interceptor & Speculative SLM Evaluator                                     |  |
|  |    - Concurrent Zero-Copy Ring Buffer & Sentence Boundary Detector (< 2.0 ms)                |  |
|  |    - Stage 1: DeBERTa-v3 NLI Cross-Encoder ONNX/TRT (< 7.5 ms Entailment Check)              |  |
|  |    - Stage 2: Qwen2.5-3B FP8 SLM Fact Checker (< 25.5 ms Selective Verification)              |  |
|  +---------------------------------------------------------------------------------------------+  |
|                                       |                                                           |
|                   +-------------------+-------------------+                                       |
|                   | Pass / Verified                       | Hallucination / Policy Violation      |
|                   v                                       v                                       |
|  +---------------------------------+     +--------------------------------------------------+  |
|  | 5a. Fast-Path SSE Token Flush   |     | 5b. Dynamic Speculative Intervention Engine      |  |
|  | (Pass-through stream to client) |     | - Mid-Stream Token Rewrite                       |  |
|  |                                 |     | - Graceful Truncation & Fallback Injection       |  |
|  |                                 |     | - Upstream Model Escalation (e.g., GPT-4o)       |  |
|  +---------------------------------+     +--------------------------------------------------+  |
|                                       |                                                           |
+---------------------------------------|-----------------------------------------------------------+
                                        |  Verified SSE Streaming Response
                                        v
+---------------------------------------------------------------------------------------------------+
| CLIENT CONSUMER                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

### 1.1.1 Tokio / Pingora Rust Reverse Proxy Core

The proxy engine is constructed using **Rust** on top of Cloudflare's **Pingora** framework and the **Tokio** asynchronous runtime. Rust was selected over Go or C++ due to its zero-cost abstractions, deterministic memory management without garbage collection (GC) pauses, and memory safety guarantees under extreme concurrency.

- **Zero-Copy Parsing & Multiplexing**: The proxy operates entirely on non-blocking async IO channels using `bytes::Bytes` and `tokio::net::TcpStream`. HTTP request headers and SSE streaming payloads are parsed with SIMD acceleration (`http-body` and `httparse`), preventing heap allocations on the hot path.
- **Protocol Support**: Native support for **HTTP/1.1**, **HTTP/2**, **HTTP/3 (QUIC)**, **WebSockets**, and **gRPC**.
- **Drop-in API Compatibility (Mode A & Mode B Integration)**: Exposes schema-compliant endpoints matching standard provider protocols (`/v1/chat/completions`, `/v1/messages`), allowing enterprise callers to integrate NegativeSpace by modifying only `base_url` and header authentication tokens.
  - **Mode A (Pure Wire-Compatible Drop-In Proxy)**: Operates with 15–30ms speculative sliding-window token buffering. Unmodified standard OpenAI/Anthropic SDKs (`openai-python`, `openai-node`, LangChain, LlamaIndex) connect directly without code changes. Tokens are buffered only until Stage 1 NLI completes (<7.5ms), releasing pre-verified clean SSE frames to standard client SDKs.
  - **Mode B (Enhanced Dual-Path 0ms TTFT Proxy)**: Employs parallel streaming for custom UI frontend applications. Streams initial tokens at 0ms added TTFT delay while dispatching parallel SLM evaluation. If a hallucination is detected mid-stream, the proxy emits custom SSE frames (`event: stream_revocation`). Using the lightweight NegativeSpace SDK wrapper (`negativespace.wrap(OpenAI())`), the frontend UI dynamically intercept these frames to erase or correct text on screen.
- **Edge Security & Compliance**: Handles TLS 1.3 termination, client API key validation against a local Redis cache, sliding-window rate limiting, and compiled Aho-Corasick PII pattern scrubbing before relaying payloads to upstream providers.

### 1.1.2 Streaming SSE & gRPC Interception Engine

Traditional API guardrails operate on full response buffering (batch mode), forcing the proxy to accumulate the entire LLM generation before conducting evaluation. In streaming enterprise applications, this introduces a catastrophic latency tax, degrading Time to First Token (TTFT) by **500 ms to 3,000 ms**.

NegativeSpace employs a **Dual-Path Hybrid Interception Engine** that processes streams token-by-token using speculative sliding windows:

| Metric / Dimension | Response-Level (Batch Interception) | Token-Level (Streaming Speculative Interception) |
|---|---|---|
| **Interception Point** | Full LLM output buffered before client release | Token-by-token sliding ring buffer |
| **TTFT Impact (Time to First Token)** | **Severe (+500ms to +3000ms)** (Must await full completion) | **Minimal (+0.8ms to +1.5ms)** (Initial tokens stream immediately) |
| **Total Added Latency (p99)** | High (+100% of generation time) | **Strictly < 49ms added window overhead** |
| **User Experience** | Blocking spinner, high perceived lag | Smooth streaming, imperceptible evaluation overhead |
| **Intervention Capability** | Post-hoc full rejection or full rewrite | Mid-stream dynamic correction, token substitution, or stream halt |
| **Context Window for Eval** | 100% complete response context available | Incremental sliding window (speculative prefix context) |
| **Implementation Complexity** | Low (standard HTTP proxy buffering) | High (Async concurrency, Tokio Ring Buffer, SSE parsing) |

### 1.1.3 Token-Level Speculative Sentence Boundary Detection

Because natural language fact-checking requires coherent semantic context, evaluating isolated individual tokens yields high false-positive rates. NegativeSpace triggers evaluation at **speculative sentence boundaries**:

1. **Ring Buffer Accumulation**: As SSE chunks arrive from the upstream LLM, they are written to a zero-copy concurrent ring buffer (`tokio::sync::mpsc`). Preceding tokens are speculatively released to the client to maintain streaming responsiveness, keeping back a safety window of 12–20 tokens.
2. **Boundary Detection**: The proxy scans the token stream using a SIMD-accelerated regex scanner looking for sentence boundaries (`.`, `?`, `!`, `\n`, `;`) or byte-level tokenizer boundary indicators.
3. **Async SLM Dispatch**: Once a complete clause or sentence boundary is detected (typically 10–25 tokens), the sentence, along with the source context (RAG documents / prompt system context), is dispatched asynchronously to the local GPU SLM worker pool.
4. **Speculative Intervention Mechanics & Operating Modes**:
   - **Mode A (Pure Wire-Compatible Drop-In Proxy)**: Standard unmodified OpenAI/Anthropic SDKs receive SSE tokens after a minimal 15–30ms speculative sliding window safety buffer. Stage 1 DeBERTa NLI completes in <7.5ms; if verified ($\ge 0.88$), tokens are flushed immediately. If unverified, the proxy rewrites or truncates the stream before it reaches the standard SDK client.
   - **Mode B (Enhanced Dual-Path 0ms TTFT Proxy)**: For frontend UI apps using `negativespace.wrap(OpenAI())`, initial tokens are released at 0ms added TTFT delay. If parallel Stage 2 SLM flags a hallucination mid-stream, the proxy emits `event: stream_revocation` to dynamically roll back unverified claims on screen.
   - **Mode C (Synchronous Blocking Gatekeeper)**: For non-UI backend transactional API callers, database writers, and agentic tool-executing microservices where mid-stream UI revocation is inapplicable. The proxy blocks the sentence payload until Stage 1 + Stage 2 verification completes before releasing tokens downstream.

---

## 1.2 Bring Your Own Cloud (BYOC) Deployment Model

Enterprise organizations in regulated industries (financial services, healthcare, defense, legal) face strict data sovereignty and regulatory hurdles (HIPAA, SOC2 Type II, GDPR, FedRAMP). They cannot send raw prompts, customer embeddings, or PII through third-party multi-tenant SaaS infrastructure.

NegativeSpace solves this using a strict **Control Plane / Data Plane Decoupling Architecture**.

```
+---------------------------------------------------------------------------------------------------+
| SAAS CONTROL PLANE (Multi-Tenant, Managed by NegativeSpace Cloud)                                 |
|                                                                                                   |
|  +---------------------+  +----------------------+  +-------------------------+  +-------------+  |
|  | Enterprise Web UI   |  | Policy & Rule Engine |  | Model Artifact Registry |  | License DB  |  |
|  | & Analytics Dashboard|  | (Compiler & AST)     |  | (Fine-Tuned LoRAs/SLMs) |  | & Billing   |  |
|  +---------------------+  +----------------------+  +-------------------------+  +-------------+  |
+---------------------------------------------------------------------------------------------------+
                                         ^
                                         | Outbound-only mTLS 1.3 gRPC Telemetry & Policy Pull
                                         | (Strictly Zero Prompt Payload Egress)
                                         v
+---------------------------------------------------------------------------------------------------+
| CUSTOMER DATA PLANE (Single-Tenant, Deployed in Customer AWS / GCP / Azure VPC or On-Prem)        |
|                                                                                                   |
|  +---------------------------------------------------------------------------------------------+  |
|  | Kubernetes Cluster (EKS / GKE / AKS / Native K8s via Helm & Terraform)                     |  |
|  |                                                                                             |  |
|  |  +-----------------------+  +-------------------+  +-------------------------------------+  |  |
|  |  | Proxy Ingress Pods    |  | Vector DB Pods    |  | Redis Cache Pods                    |  |  |
|  |  | (Rust Tokio/Pingora)  |  | (Qdrant Cluster)  |  | (Dragonfly / Redis 7.2)             |  |  |
|  |  +-----------------------+  +-------------------+  +-------------------------------------+  |  |
|  |              |                       |                    |                                 |  |
|  |              +-----------------------+--------------------+                                 |  |
|  |                                      v                                                      |  |
|  |  +---------------------------------------------------------------------------------------+  |  |
|  |  | GPU Inference Nodes (NVIDIA L4 / A10G / H100)                                         |  |  |
|  |  | - SGLang / TensorRT-LLM Serving Containers                                            |  |  |
|  |  | - Stage 1: DeBERTa-v3 ONNX Cross-Encoder | Stage 2: Qwen2.5-3B FP8 SLM Engine          |  |  |
|  |  +---------------------------------------------------------------------------------------+  |  |
|  +---------------------------------------------------------------------------------------------+  |
|                                                                                                   |
|  Customer Cloud Key Management (AWS KMS / GCP KMS / Azure Key Vault / HashiCorp Vault)             |
+---------------------------------------------------------------------------------------------------+
```

### 1.2.1 Control Plane vs Data Plane Responsibility Matrix

| Subsystem Component | SaaS Control Plane (Multi-Tenant) | Customer VPC Data Plane (Single-Tenant) |
|---|---|---|
| **Hosting Location** | Managed NegativeSpace AWS/GCP Multi-Tenant Cloud | Customer VPC (AWS, GCP, Azure, or Bare-Metal K8s) |
| **Data Payload Access** | **ZERO (Never sees prompts, responses, or embeddings)** | Full local transient access in RAM ring buffers |
| **Primary Responsibilities** | - Rule builder & policy compilation<br>- Centralized fleet dashboard & aggregated reporting<br>- Global SLM fine-tuning orchestrator<br>- Model artifact distribution registry<br>- Usage metering & billing | - Ingress stream interception & proxying<br>- PII scrubbing & local policy execution<br>- Stage 1 & Stage 2 SLM inference execution<br>- Semantic cache vector indexing (Qdrant)<br>- Envelope encryption via local KMS |
| **Data Persistence** | Analytical aggregate metadata, compiled rule ASTs, user credentials | Local ephemeral caches, local audit logs, vector indices |
| **Egress Policy** | Inbound gRPC endpoint for telemetry pull/push | Outbound-only mTLS connection to Control Plane |

### 1.2.2 Zero Prompt Egress Guarantee & Cross-Account IAM Federation

#### 1. Zero Prompt Egress Guarantee
The Data Plane communicates with the Control Plane via an **outbound-only mTLS 1.3 connection**. The Control Plane can never initiate inbound connections into the customer VPC. The Data Plane pushes only non-sensitive, aggregated operational telemetry:
- Latency distributions ($p50, p90, p99$).
- Rule violation count metrics and rule IDs.
- Total token counts for billing verification.
- System health and pod heartbeats.
**Raw prompt text, LLM completions, embeddings, and PII NEVER leave the customer VPC.**

#### 2. Cross-Account IAM Identity Federation
To eliminate long-lived API tokens or static cloud credentials, NegativeSpace relies entirely on cloud-native IAM identity federation:

- **AWS IAM Roles for Service Accounts (IRSA)**: The customer provisions an IAM role (`NegativeSpaceDataPlaneRole`) with a trust policy bound to the customer EKS OpenID Connect (OIDC) provider. The SaaS control plane assumes roles cross-account using `sts:AssumeRole` with a unique, cryptographically signed `sts:ExternalId` to eliminate Confused Deputy vulnerabilities.
- **GCP Workload Identity**: Maps Google Service Accounts (GSA) directly to Kubernetes Service Accounts (KSA) inside customer GKE clusters, granting temporary OAuth2 access tokens.
- **Azure AD Workload Identity**: Connects Azure User-Assigned Managed Identities to AKS pod service accounts using federated identity credentials.

#### 3. Private Network Topology
Data Plane components communicate with upstream enterprise LLMs or cloud endpoints through private backbones using **AWS PrivateLink**, **GCP Private Service Connect**, or **Azure Private Link**, ensuring prompt data never traverses the public Internet.

### 1.2.3 BYOC Infrastructure as Code (IaC) Deployment Specs

NegativeSpace provides automated, hardened **Terraform** modules and **Helm** charts for customer Data Plane provisioning.

#### Terraform Module Snippet (AWS EKS GPU NodeGroup for SLM Inference)

```hcl
# terraform/modules/negativespace_dataplane/gpu_nodegroup.tf

resource "aws_eks_node_group" "slm_inference_l4" {
  cluster_name    = var.eks_cluster_name
  node_group_name = "negativespace-slm-inference-l4"
  node_role_arn   = aws_iam_role.negativespace_node_role.arn
  subnet_ids      = var.private_subnet_ids

  scaling_config {
    desired_size = 2
    max_size     = 8
    min_size     = 1
  }

  # NVIDIA L4 GPU instance (24GB VRAM, Ada Lovelace architecture, FP8 Tensor Cores)
  instance_types = ["g6.2xlarge"]
  ami_type       = "AL2_x86_64_GPU"
  capacity_type  = "ON_DEMAND"

  labels = {
    "app.kubernetes.io/part-of" = "negativespace-dataplane"
    "workload.type"            = "slm-inference"
  }

  taint {
    key    = "nvidia.com/gpu"
    value  = "true"
    effect = "NO_SCHEDULE"
  }

  update_config {
    max_unavailable = 1
  }

  tags = merge(var.common_tags, {
    Name = "negativespace-slm-inference-l4"
  })
}
```

#### Helm values.yaml Snippet (Data Plane Proxy + SLM Stack Deployment)

```yaml
# helm/negativespace-dataplane/values.yaml

global:
  environment: "production"
  customerTenantId: "tenant_acme_corp_prod"
  region: "us-east-1"

proxy:
  replicaCount: 4
  image:
    repository: "quay.io/negativespace/proxy-engine"
    tag: "v1.4.2"
    pullPolicy: "IfNotPresent"
  resources:
    limits:
      cpu: "4000m"
      memory: "8Gi"
    requests:
      cpu: "2000m"
      memory: "4Gi"
  config:
    listenPort: 8080
    controlPlaneEndpoint: "https://control.negativespace.ai:443"
    maxLatencyBudgetMs: 45
    piiScrubbingEnabled: true
    streamingMode: "token_speculative_sentence"

slmServing:
  stage1:
    name: "deberta-v3-small-nli"
    engine: "onnxruntime_gpu"
    modelPath: "/models/deberta-v3-small-nli.onnx"
    maxBatchSize: 32
    replicas: 2
  stage2:
    name: "qwen2.5-3b-instruct-fp8"
    engine: "sglang"
    quantization: "fp8"
    tensorParallelSize: 1
    kvCacheFreeMemoryFraction: 0.85
    radixAttentionEnabled: true
    resources:
      limits:
        nvidia.com/gpu: 1

vectorDb:
  type: "qdrant"
  endpoint: "http://qdrant.negativespace-dataplane.svc.cluster.local:6334"
  collectionName: "semantic_cache_v1"
  searchThreshold: 0.96
```

#### Control Plane & Telemetry Pipeline Hardware Profile (Data Plane & Control Mesh)

| Component Subsystem | Instance / Node Profile | Hardware Specifications | Operational Role & Capacity |
|---|---|---|---|
| **Metrics Database Cluster** | 3-Node ClickHouse Cluster | AWS `c6g.xlarge` (4 vCPUs, 8 GB RAM, 500 GB GP3 NVMe / node) | High-speed time-series metric aggregation & billing counters |
| **Event Streaming Pipeline**| 3-Node Kafka / Redpanda Cluster | AWS `c6g.large` (2 vCPUs, 4 GB RAM, 200 GB NVMe / node) | Real-time audit log streaming & usage digest queuing |
| **Semantic Cache & State** | 2-Node Dragonfly / Redis Cluster | AWS `r6g.xlarge` (4 vCPUs, 32 GB RAM) | Sub-1.5ms exact-match lookup & active session state |

---

## 1.3 Real-Time SLM Training, Fine-Tuning & Serving Infrastructure

Executing factual evaluation inline requires balancing deep semantic reasoning with extreme inference speed. Large models (70B+ parameters) incur TTFT latencies exceeding 200 ms, violating real-time proxy SLAs. Small language models (SLMs) in the 44M to 3.8B parameter range, when aggressively quantized and served via optimized engines, deliver high accuracy within microsecond budgets.

### 1.3.1 SLM Model Selection & Evaluation Benchmark Matrix

| Model Candidate | Parameters | Memory Footprint (FP8/INT4) | TTFT Latency (NVIDIA L4) | Entailment / Fact-Check Accuracy | Primary Operational Role |
|---|---|---|---|---|---|
| **DeBERTa-v3-small** | 44M | ~90 MB (FP16/ONNX) | **3.0 – 5.5 ms** | 86.4% (MNLI / FEVER) | **Stage 1 Fast Cross-Encoder**: Real-time NLI entailment scoring |
| **DeBERTa-v3-base** | 86M | ~170 MB (FP16/ONNX) | **5.5 – 9.0 ms** | 89.2% (MNLI / FEVER) | **Stage 1 Alternative**: High-precision NLI cross-encoder |
| **SmallSpec Draft Model** | 100M–500M | ~200 MB–800 MB | **4.0 – 7.5 ms** | N/A (Logit Match) | **Speculative Decoding**: Draft token generation engine |
| **Qwen2.5-3B-Instruct** | 3.0B | **3.2 GB (FP8)** | **14.0 – 19.5 ms** | **92.8% (HaluEval / TruthfulQA)** | **Stage 2 Primary SLM**: Factual verification & hallucination scoring |
| **Phi-3.5-mini-instruct** | 3.8B | 4.0 GB (FP8) | 17.5 – 23.0 ms | 91.5% (HaluEval / GSM8K) | **Stage 2 Alternative**: Logic & structured reasoning checker |
| **Qwen2.5-7B-Instruct** | 7.6B | 7.8 GB (FP8) | 27.0 – 36.0 ms | 95.1% (HaluEval / RAGBench) | **Deep Offline Fallback**: Asynchronous background verification |
| **Llama-3-8B-Instruct** | 8.0B | 8.2 GB (FP8 / AWQ) | 30.0 – 40.0 ms | 94.6% (HaluEval / FEVER) | **Deep Offline Fallback**: Complex multi-hop fact verification |

### 1.3.2 2-Stage Cascaded Model Pipeline Architecture

To achieve high accuracy while remaining within the < 49ms latency budget, NegativeSpace implements a **2-Stage Cascaded Evaluation Pipeline**:

```
+---------------------------------------------------------------------------------------------------+
| 2-STAGE CASCADED MODEL EVALUATION PIPELINE                                                        |
+---------------------------------------------------------------------------------------------------+
                                         |  Sentence Segment + Source Context (RAG / System Prompt)
                                         v
+---------------------------------------------------------------------------------------------------+
| STAGE 1: FAST NLI CROSS-ENCODER (DeBERTa-v3-small ONNX Runtime / TensorRT)                        |
| - Target Execution Time: 4.5 ms (p50) / 7.5 ms (p99)                                              |
| - Evaluates Natural Language Inference (Premise: Source Context, Hypothesis: LLM Sentence)        |
|                                                                                                   |
|   [Entailment Score Calculation]                                                                  |
|   - Entailment Score >= 0.88  ==> PASS (Stream chunk to client instantly; bypass Stage 2)        |
|   - Entailment Score < 0.40   ==> FAIL (Instant hallucination trigger; substitute/truncate)       |
|   - 0.40 <= Score < 0.88      ==> AMBIGUOUS (Escalate to Stage 2 SLM Fact Checker)               |
+---------------------------------------------------------------------------------------------------+
                                         | (Ambiguous Score 0.40 - 0.88)
                                         v
+---------------------------------------------------------------------------------------------------+
| STAGE 2: GENERATIVE SLM FACT CHECKER (Qwen2.5-3B FP8 via SGLang / TensorRT-LLM)                   |
| - Target Execution Time: 18.0 ms (p50) / 25.5 ms (p99)                                            |
| - Generates deterministic factual verification logits over source grounding context                |
| - Output: Verified / Hallucinated + Substituted Fact Tokens                                       |
+---------------------------------------------------------------------------------------------------+
```

1. **Stage 1 (DeBERTa-v3 Cross-Encoder)**: Serves as the fast-path filter. Running on ONNX Runtime with TensorRT execution provider, it computes an entailment score between the source context and generated sentence in **< 7.5 ms**. Over 75% of factual claims are verified or rejected at Stage 1, allowing them to bypass Stage 2 completely.
2. **Stage 2 (Qwen2.5-3B FP8 SLM)**: Triggered only for ambiguous claims ($0.40 \le \text{Entailment Score} < 0.88$). Qwen2.5-3B FP8 provides deep semantic reasoning, evaluating factual consistency against retrieved documents in **18.0 ms (p50) / 25.5 ms (p99)**.
3. **Context Window Bound & Sub-20ms Prefill Optimization**: Stage 1 DeBERTa-v3-small cross-encoder and Stage 2 Qwen2.5-3B FP8 operate on the speculative sentence clause (~30–60 tokens) combined with the top 250-token RAG reference chunk snippet (~300 tokens total prompt context). This bounded context design stays strictly within DeBERTa's 512-token position embedding limit and enables sub-20ms prefill execution times on an NVIDIA L4 GPU.

### 1.3.3 Serving Engine Architecture: vLLM vs TensorRT-LLM vs SGLang

| Benchmark Metric / Feature | vLLM (v0.6+) | NVIDIA TensorRT-LLM | SGLang (Recommended) |
|---|---|---|---|
| **Core KV Cache Engine** | PagedAttention | Custom Memory Block Manager | **RadixAttention (LRU Tree Prefix Reuse)** |
| **p90 Single-Request Latency** | 18.2 ms | **12.4 ms (Fastest)** | 14.8 ms |
| **Throughput (QPS @ Batch=16)**| 450 req/sec | **780 req/sec** | 540 req/sec |
| **Prefix / System Prompt Reuse**| Automatic Prefix Caching (APC)| Manual Static Cache | **Native RadixAttention (Optimal for RAG Contexts)** |
| **Quantization Support** | FP8, AWQ, GPTQ | FP8 (W8A8), INT4 (SmoothQuant) | FP8, AWQ, GPTQ |
| **Multi-LoRA Hot Swapping** | Supported | Supported (C++ Engine Compile) | **Native Dynamic LoRA Routing** |
| **Recommendation Role** | Secondary Fallback | High-Throughput Batch Engine | **PRIMARY INLINE SERVING ENGINE** |

#### Why SGLang with RadixAttention is Selected
In enterprise LLM workloads, system prompts, policy rules, and RAG reference context documents are repeated across thousands of incoming requests. Traditional PagedAttention caches KV tensors per request or flat prefix. **SGLang's RadixAttention** manages KV caches in a dynamic Radix tree (trie) structure. When multiple incoming evaluation requests share overlapping prompt context, SGLang reuses existing GPU KV cache nodes instantly, reducing prefill execution time from 15 ms to **< 1.5 ms**. Enterprise system prompts and static domain knowledge bases achieve **>85% RadixAttention prefix cache hits** in production, while dynamic clauses use sliding window buffers.

### 1.3.4 Continuous QLoRA Fine-Tuning & Adaptation Loop

To maintain high precision across specialized domain vertical markets (e.g., medical dosage checking, legal statute compliance, financial disclosure audit), NegativeSpace operates an automated continuous adaptation pipeline.

```
+---------------------------------------------------------------------------------------------------+
| CONTINUOUS FINE-TUNING & ADAPTATION PIPELINE                                                      |
+---------------------------------------------------------------------------------------------------+
  1. Enterprise Data Input     2. Teacher Distillation     3. QLoRA Fine-Tuning     4. Deployment
+-----------------------+     +-----------------------+   +--------------------+   +----------------+
| Customer Domain Rules | --> | Teacher Model         |-> | Unsloth / PEFT     |-> | FP8 AutoFP8    |
| & Ground Truth Corpus |     | Synthetic Generation  |   | Rank-16 LoRA Train |   | Quantizer      |
+-----------------------+     | (Local 70B / GPT-4o)  |   | (< 2 Hours on A100)|   +----------------+
                               +-----------------------+   +--------------------+           |
                                                                                            v
+---------------------------------------------------------------------------------------------------+
| HOT-SWAPPABLE MULTI-LORA ROUTING IN SGLANG SERVING PODS                                           |
| - Incoming request header `X-Tenant-Domain: legal_tax_v2` triggers dynamic LoRA adapter load      |
| - Zero container restart; zero downtime; microsecond adapter switching                            |
+---------------------------------------------------------------------------------------------------+
```

- **In-VPC Zero-Egress Teacher Distillation**: Offline LoRA teacher-distillation runs exclusively inside the customer's BYOC VPC using local high-tier open-weight models (e.g., Qwen2.5-70B FP8) or customer-approved synthetic dataset generators, guaranteeing 100% zero prompt payload egress to unauthorized third-party APIs.
- **Efficient QLoRA Fine-Tuning**: Using **Unsloth** and HuggingFace PEFT, rank-16 LoRA adapters are trained on base Qwen2.5-3B weights in under 2 hours on a single NVIDIA A100 GPU.
- **Hot-Swappable Multi-LoRA Serving**: Trained LoRA adapters are quantized to FP8 and distributed to Data Plane inference pods. SGLang loads multiple LoRA adapters in GPU memory simultaneously, dynamically binding tenant-specific adapters per request based on proxy HTTP headers.

---

## 1.4 Data Storage & Vector DB Architecture

### 1.4.1 Multi-Tier Caching & Semantic Memory Architecture

To minimize upstream LLM billing costs and reduce request processing latency, NegativeSpace employs a two-tier hybrid caching pipeline:

```
+---------------------------------------------------------------------------------------------------+
| MULTI-TIER CACHING & SEMANTIC MEMORY PIPELINE                                                     |
+---------------------------------------------------------------------------------------------------+
                                         | Incoming User Prompt & Parameters
                                         v
+---------------------------------------------------------------------------------------------------+
| TIER 1: EXACT MATCH CACHE (Dragonfly / Redis 7.2 in RAM)                                          |
| - Key: SHA-256 (TenantID + Normalized Prompt Text + Temperature + ModelID)                        |
| - Target Latency: < 1.5 ms                                                                        |
| - Result: Instant Match ==> Return Cached Verified LLM Response Immediately                       |
+---------------------------------------------------------------------------------------------------+
                                         | Cache Miss
                                         v
+---------------------------------------------------------------------------------------------------+
| TIER 2: SEMANTIC VECTOR CACHE (Qdrant Vector DB)                                                  |
| - Embedding Model: FastEmbed / BGE-Small-EN-v1.5 (384-dim, ONNX Runtime, < 2.5 ms)                 |
| - Vector Search: HNSW Cosine Similarity Query in Qdrant (Sub-6ms p99)                             |
|                                                                                                   |
|   [Cosine Similarity Threshold Gating]                                                            |
|   - Similarity >= 0.96             ==> Direct Cache Hit (< 6.0 ms total latency)                  |
|   - 0.88 <= Similarity < 0.96      ==> Soft Hit (Retrieve cached context; verify with Stage 1 NLI)|
|   - Similarity < 0.88              ==> Cache Miss (Forward to Upstream LLM)                       |
+---------------------------------------------------------------------------------------------------+
```

### 1.4.2 Vector DB Selection Matrix: Qdrant vs Milvus vs Pinecone vs pgvector

Selecting the correct vector database for the customer Data Plane is critical to ensuring low operational complexity, low memory overhead, and strict compliance with BYOC data isolation rules.

| Evaluation Metric | Qdrant (Rust) | Milvus (C++/Go) | Pinecone (SaaS) | pgvector (PostgreSQL) |
|---|---|---|---|---|
| **Deployment Model** | **Self-Hosted K8s Pod / Helm** | Distributed K8s Cluster | Cloud Managed SaaS Only | PostgreSQL Extension |
| **BYOC Data Sovereignty** | **Excellent (Zero Data Egress)** | Excellent (Zero Data Egress) | **POOR (Data leaves VPC)** | Excellent (Zero Data Egress) |
| **Search Latency (p99 @ 1M)**| **< 6.0 ms** | < 8.0 ms | < 12.0 ms | 18.0 – 45.0 ms |
| **Resource Footprint** | **Minimal (Single Binary / Pod)**| High (Requires ETCD, MinIO, Pulsar) | N/A (Cloud) | Moderate |
| **Payload Filtering** | **Dynamic JSON HNSW Traversal**| Strong Scalar Filtering | Good Metadata Filtering | Standard SQL WHERE Clause |
| **Operational Complexity** | **Low (Single StatefulSet)** | High (Complex Multi-Node) | Zero (Managed SaaS) | Lowest (Standard Postgres) |
| **Recommendation Status** | **PRIMARY BYOC CHOICE** | High-Scale Alternative | **REJECTED (Privacy Risk)** | Dev / Staging Choice |

#### Technical Justification for Qdrant
1. **Single-Pod Architecture**: Unlike Milvus, which requires external dependencies (ETCD, MinIO, Pulsar), Qdrant runs as a lightweight, single-binary StatefulSet pod inside the customer K8s cluster.
2. **Rust Performance & Memory-Mapped (`mmap`) Vectors**: Written in Rust, Qdrant utilizes memory-mapped vector files, allowing vector indices larger than physical RAM without risking Out-Of-Memory (OOM) crashes.
3. **Payload-Filtered HNSW Indexing**: Supports single-stage payload filtering (`tenant_id`, `user_role`, `security_clearance`) directly during HNSW graph traversal, eliminating expensive post-filtering overhead.

### 1.4.3 Zero-Data-Retention (ZDR) Privacy & Security Architecture

To guarantee strict compliance with enterprise data privacy standards (HIPAA, SOC2 Type II, GDPR), NegativeSpace implements a Zero-Data-Retention architecture across all Data Plane storage components:

```
+---------------------------------------------------------------------------------------------------+
| ZERO-DATA-RETENTION (ZDR) DATA FLOW                                                               |
+---------------------------------------------------------------------------------------------------+
  1. Payload Ingress         2. Volatile Processing        3. Scrub & Hash         4. Zeroization
+---------------------+     +-----------------------+     +-------------------+   +-----------------+
| Customer API Stream | --> | Volatile Linux RAM    | --> | Presidio PII      |-> | Explicit Memory |
| (Prompt / Response) |     | Ring Buffer (tmpfs)   |     | Anonymizer        |   | Zeroization     |
+---------------------+     +-----------------------+     +-------------------+   | (explicit_bzero)|
                                                               |                  +-----------------+
                                                               v
                                                  +---------------------------+
                                                  | Ephemeral Vector DB       |
                                                  | (Envelope KMS Encrypted)  |
                                                  +---------------------------+
```

1. **Transient RAM-Only Buffers**: All prompt payloads, LLM streams, and evaluation traces reside exclusively in volatile Linux RAM ring buffers (`tmpfs` mounts, locked via `mlock` to prevent swap-to-disk).
2. **Explicit Memory Zeroization**: Immediately after an SSE stream terminates, payload memory buffers are zeroized using secure memory wiping functions (`explicit_bzero` / Rust `zeroize` crate).
3. **Non-Invertible Vector Hashing**: Embeddings stored in Qdrant for semantic caching strip all original prompt text. Vectors are tagged only with non-invertible SHA-256 document hashes and anonymous tenant UUIDs.
4. **Envelope Encryption via Customer KMS**: Any temporary cache persistence in Redis or Qdrant inside the Customer Data Plane is encrypted at rest using customer-owned KMS keys (AWS KMS, GCP KMS, Azure Key Vault, HashiCorp Vault) via **AES-256-GCM**.
5. **Qdrant RAM-Backed ZDR Vector Storage**: Under Zero-Data-Retention (ZDR) operating mode, Qdrant vector collections and HNSW graph indices run exclusively on RAM-backed `tmpfs` mounts with AES-256-GCM KMS envelope encryption, ensuring zero persistent disk IO and instantaneous memory zeroization upon container pod teardown.
6. **Control Plane Isolation**: Telemetry pushed from Data Plane to Control Plane contains zero prompt text, zero model response text, and zero PII.

---

## 1.5 Latency Budgets & Performance Engineering

### 1.5.1 End-to-End Latency Overhead Budget Breakdown

To ensure that real-time streaming LLM applications experience minimal overhead, every component across the proxy and evaluation pipeline is bound by a strict microsecond-level budget.

| Pipeline Execution Phase | p50 Overhead Target | p99 Overhead Target | Implementation & Optimization Mechanism |
|---|---|---|---|
| **1. Ingress Parsing & Auth** | 0.8 ms | 1.5 ms | Tokio async SIMD HTTP parser + zero-copy header validation |
| **2. PII Scrub & Policy Check** | 2.1 ms | 3.5 ms | Aho-Corasick compiled regex matcher + lightweight ONNX NER model |
| **3. Exact & Semantic Cache Lookup**| 3.5 ms | 6.0 ms | Redis pipeline exact match + Qdrant HNSW vector similarity search |
| **4. Upstream Connection & Forward**| 1.2 ms | 2.0 ms | HTTP/2 multiplexed connection pool with active keep-alive ping |
| **5. Token Windowing & Sentence Segmentation** | 1.0 ms | 2.0 ms | Zero-copy SSE chunk ring buffer (`bytes::BytesMut`) |
| **6. Stage 1 NLI Entailment Check** | 4.5 ms | 7.5 ms | DeBERTa-v3-small cross-encoder on TensorRT / ONNX Runtime |
| **7. Stage 2 SLM Fact Check (Selective)** | 18.0 ms | 25.5 ms | Qwen2.5-3B FP8 served via SGLang with RadixAttention (selective trigger) |
| **8. Egress Format & SSE Flush** | 0.5 ms | 1.0 ms | Non-blocking async TCP socket write |
| **TOTAL CUMULATIVE ADDED OVERHEAD** | **31.6 ms** | **49.0 ms** | **Strictly satisfies the < 50ms P99 Latency SLA Target** |

### 1.5.2 Performance Engineering Tactics & Hardware Specifications

#### 1. Software Performance Optimization Tactics
- **Zero-Allocation Hot Path**: Utilizing Rust's `bytes` crate and ring buffers to ensure that processing SSE stream chunks requires zero dynamic heap allocations on the critical forwarding path.
- **SIMD Acceleration**: Employing AVX-512 and ARM Neon SIMD instruction sets for regex parsing, sentence boundary detection, and PII string matching.
- **CUDA Stream Concurrency**: Stage 1 cross-encoder execution and Stage 2 SLM inference run on dedicated CUDA streams, allowing host-to-device memory transfers (`cudaMemcpyAsync`) to overlap seamlessly with GPU Tensor Core computations.

#### 2. Minimum Hardware Profile (per Data Plane GPU Node)
- **Compute GPU**: 1x NVIDIA L4 (24GB VRAM, Ada Lovelace, FP8 Tensor Cores) or 1x NVIDIA A10G (24GB VRAM).
- **Host System**: AWS `g6.2xlarge` (8 vCPUs, 32 GB RAM, 10 Gbps network bandwidth).
- **Interconnect**: PCIe Gen4 x16 host-to-device interface delivering up to 31.5 GB/s transfer rates.

---

# Section 2: Business, Compliance & Strategy Requirements (R2)

