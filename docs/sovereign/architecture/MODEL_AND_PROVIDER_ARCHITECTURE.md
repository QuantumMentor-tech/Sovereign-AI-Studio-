# Model and Provider Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Model Abstraction Layer

All model access goes through a single provider-neutral interface. No agent, tool, or
memory service ever calls a model runtime or external provider directly.

```mermaid
graph LR
    SC["Sovereign Core\n(Router)"]
    MA["Model Runtime Adapter\n(Neutral Interface)"]
    LR1["Local Runtime A\n(llama.cpp-compat)"]
    LR2["Local Runtime B\n(Transformers-compat)"]
    LR3["NanoText-Core Runtime\n(via ForgeMind Adapter)"]
    PG["Provider Gateway\n(External)"]
    PA1["OpenAI Adapter"]
    PA2["Anthropic Adapter"]
    PA3["Gemini Adapter"]
    PAN["...other adapters"]

    SC --> MA
    MA --> LR1
    MA --> LR2
    MA --> LR3
    MA --> PG
    PG --> PA1
    PG --> PA2
    PG --> PA3
    PG --> PAN
```

---

## 2. Model Runtime Adapter Interface

Every model runtime must implement this contract:

| Method | Description |
|---|---|
| `discover()` | Scan configured locations for compatible model files |
| `register(model_path, profile)` | Add a model to the registry |
| `validate(model_id)` | Check integrity, format compatibility, and hardware fit |
| `load(model_id)` | Load model into memory (starts the loading lifecycle) |
| `unload(model_id)` | Release model from memory |
| `generate(model_id, request)` | Start text generation; returns cancellable stream |
| `stream(job_id)` | Consume a token stream from an active generation |
| `cancel(job_id)` | Cancel active generation cleanly |
| `count_tokens(model_id, text)` | Count tokens for context estimation |
| `estimate_context_use(model_id, request)` | Estimate token use before generation |
| `report_capabilities(model_id)` | Return capability flags (tool use, vision, etc.) |
| `report_resources(model_id)` | Return GPU/CPU/RAM requirements |
| `report_health(model_id)` | Return current health status |
| `benchmark(model_id, benchmark_config)` | Run benchmark and record results |
| `quarantine(model_id, reason)` | Mark model unavailable without deleting |
| `deregister(model_id)` | Remove model from registry |

---

## 3. Model Profile

Each registered model has a profile defining its characteristics and policies.

| Field | Description |
|---|---|
| `model_id` | Stable unique identifier |
| `display_name` | Human-readable name |
| `runtime` | Which adapter handles this model |
| `model_path` | Filesystem path or provider endpoint identifier |
| `quantization` | Precision and quantization format (if applicable) |
| `context_length` | Maximum context window in tokens |
| `supported_modalities` | text, code, vision, audio (text only for initial models) |
| `tool_use_capable` | Whether model supports structured tool call format |
| `streaming_capable` | Whether model supports token streaming |
| `hardware_requirements` | Minimum CPU/GPU/RAM |
| `privacy_classification` | local / external-provider / hybrid |
| `cost_classification` | free / metered / subscription |
| `intended_agents` | List of agent IDs this profile is suited for |
| `fallback_model_id` | Model to use if this one fails or is unavailable |
| `health_status` | discovered / registered / validating / ready / loaded / busy / offline / failed / quarantined |
| `version` | Profile version for migration compatibility |

---

## 4. Model Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Discovered
    Discovered --> Registered : register()
    Registered --> Validating : validate()
    Validating --> Ready : validation passes
    Validating --> Failed : validation fails
    Ready --> Loading : load()
    Loading --> Loaded : load complete
    Loading --> Failed : load error
    Loaded --> Busy : generation started
    Busy --> Loaded : generation complete or cancelled
    Loaded --> Unloading : unload()
    Unloading --> Ready : unload complete
    Ready --> Quarantined : quarantine(reason)
    Loaded --> Quarantined : quarantine(reason)
    Failed --> Registered : re-register after fix
    Quarantined --> [*] : deregister()
```

---

## 5. Model Routing Flow

```mermaid
flowchart TD
    A["Task from Sovereign Core"]
    B{"Local-only\nmode?"}
    C["Select local model\nfrom registry"]
    D{"Local model\navailable?"}
    E["Load and use\nlocal model"]
    F{"Provider\nconfigured?"}
    G{"User\napproval?"}
    H["Route to\nProvider Gateway"]
    I["Escalate to user:\nno model available"]

    A --> B
    B -->|Yes| C
    B -->|No| C
    C --> D
    D -->|Yes| E
    D -->|No| B
    B -->|local-only| I
    B -->|not local-only| F
    F -->|No| I
    F -->|Yes| G
    G -->|Approved| H
    G -->|Rejected| I
```

---

## 6. External Provider Gateway

### Provider Adapter Contract

| Method | Description |
|---|---|
| `list_models(provider_id)` | Return available models for this provider |
| `validate_credentials(provider_id)` | Test API key validity without storing result in logs |
| `stream_request(request)` | Submit request and stream response |
| `cancel(request_id)` | Cancel in-progress request where supported |
| `report_usage(request_id)` | Return token counts and cost estimate |
| `normalize_error(raw_error)` | Map provider-specific errors to platform error types |
| `declare_retention(provider_id)` | Return known data-retention implications |

### Privacy Record Per Provider Call

Every outbound provider call must record:
- Provider ID
- Model used
- Request purpose (task type)
- Data categories sent (e.g., "user text — no PII detected")
- User approval reference (if required)
- Redaction applied
- Timestamp
- Estimated tokens sent / received
- Result status

Full request content is NOT stored unless user's retention policy explicitly allows it.

### Provider Security

- API keys stored in OS credential manager only (never SQLite, never renderer)
- Provider calls blocked in local-only mode
- Provider adapters isolated — failure of one adapter does not affect others
- Rate limiting and cost controls enforced per provider configuration
- Provider responses treated as untrusted external input

---

## 7. Streaming Architecture

```mermaid
sequenceDiagram
    participant MR as Model Runtime
    participant B as Backend (Executor)
    participant M as Electron Main
    participant R as Renderer

    MR->>B: token_event{token, jobId}
    B->>B: apply redaction / classification
    B->>M: SSE event{token, jobId, progress}
    M->>R: bridge.stream.emit(token, jobId)
    R->>R: append token to UI

    Note over MR,R: On cancellation:
    R->>M: bridge.cancel(jobId)
    M->>B: POST /jobs/{jobId}/cancel
    B->>MR: cancellationToken.cancel()
    MR->>B: CancelledEvent
    B->>M: SSE{status: cancelled}
    M->>R: bridge.stream.cancelled(jobId)
```

---

## 8. Embedding Architecture

Embeddings are generated locally where possible to avoid sending user content to external services.

| Strategy | When Used | Privacy |
|---|---|---|
| Local embedding model | Default — always attempted first | All data stays local |
| Quantized local embedding | When GPU limited | All data stays local |
| External embedding provider | Only if explicitly configured and user approves | Requires privacy check and user consent |

Embedding vectors are stored in the local vector index and never transmitted externally
unless the user explicitly configures an external embedding provider.
