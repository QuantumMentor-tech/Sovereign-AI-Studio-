# Model, Agent, Tool, and Provider Standards

> **Status:** Defined — Phase 2 Step 8
> **See also:** `docs/sovereign/architecture/MODEL_AND_PROVIDER_ARCHITECTURE.md`
> **See also:** `docs/sovereign/architecture/AGENT_AND_ORCHESTRATION_ARCHITECTURE.md`
> **See also:** `docs/sovereign/architecture/TOOL_SANDBOX_AND_PLUGIN_ARCHITECTURE.md`

---

## 1. Model Runtime Adapter Standards

Every model runtime adapter must implement the `ModelRuntimeProtocol`:

**Required capabilities:**
`discover()` `register()` `validate()` `load()` `unload()` `generate()` `stream()` `cancel()`
`count_tokens()` `estimate_context_use()` `report_capabilities()` `report_resources()`
`report_health()` `benchmark()` `quarantine()` `deregister()`

**Rules:**
- No runtime-specific logic may leak into agent code or domain services
- All adapters must declare `weights_only=True` on checkpoint/model loading
- All adapters must handle cancellation correctly
- All adapters must handle OOM gracefully (catch CUDA OOM, return structured error)
- Adapter failures must not crash the main backend process
- Model loading is never triggered implicitly — it is always an explicit operation

---

## 2. Provider Adapter Standards

Every external LLM provider adapter must:

```python
class ProviderAdapterProtocol(Protocol):
    def list_models(self) -> list[ModelInfo]: ...
    def validate_credentials(self) -> bool: ...        # never logs key
    def estimate_capabilities(self) -> CapabilitySet: ...
    async def stream_request(self, req: ProviderRequest) -> AsyncIterator[str]: ...
    async def cancel(self, request_id: str) -> None: ...
    def report_usage(self, request_id: str) -> UsageRecord: ...
    def normalize_error(self, raw_error: Exception) -> SovereignError: ...
    def declare_retention_policy(self) -> RetentionDeclaration: ...
    def declare_regional_limits(self) -> list[str]: ...
```

**Rules:**
- Provider-specific SDK code must remain isolated inside the adapter
- Adapters must not expose provider SDK types to domain code
- Credentials must never be logged, even partially
- Provider responses must be validated before returning to domain code
- Timeouts must be enforced on every request
- Rate-limit errors must be handled with configurable backoff
- All provider calls must be fully blocked in local-only mode

---

## 3. Agent Standards

Every agent requires a versioned manifest:

```json
{
  "agent_id": "sovereign.coder",
  "display_name": "Sovereign Coder",
  "description": "...",
  "domain": "software_development",
  "version": "1.0.0",
  "compatibility_version": "1",
  "status": "planned",
  "supported_intents": ["explain_code", "propose_change", "run_tests"],
  "required_tools": ["file.read", "git.read"],
  "optional_tools": ["file.write", "git.write", "terminal.sandboxed"],
  "default_model_profile": "sovereign-coder-default",
  "fallback_model_profile": "sovereign-assistant-default",
  "memory_policy": { "conversation": true, "long_term": false, "project": true },
  "approval_policy": { "file_write": true, "git_commit": true, "terminal": true },
  "risk_level": "medium_to_high",
  "output_schemas": ["code_change_report"],
  "evaluation_suite": "sovereign.coder.eval",
  "high_risk_domain": false
}
```

**No hidden autonomy — agents must NOT:**
- Send email without approval gate
- Publish social content without per-post approval
- Delete files without explicit approval and rollback support
- Run destructive shell commands without approval
- Push Git changes without user approval
- Upload data to external services without visible policy check
- Change model versions silently
- Install plugins silently

**Agent isolation requirements:**
- An agent receives only the declared context, memory, knowledge, tools, and model access
- An agent cannot access another agent's working memory or session context
- An agent cannot expand its own tool permissions at runtime

---

## 4. Tool Standards

Every tool must declare a manifest before being registered:

```python
@dataclass
class ToolManifest:
    tool_id: str                    # stable unique ID
    version: str                    # semver
    description: str
    input_schema: dict              # JSON Schema
    output_schema: dict             # JSON Schema
    permission_class: PermissionClass
    risk_level: str                 # none / low / medium / high / critical
    supported_platforms: list[str]
    timeout_seconds: int
    cancellation_support: bool
    rollback_support: bool
    network_required: bool
    filesystem_scope: str           # workspace / declared_paths / read_only / none
    approval_required: str          # none / preview / explicit
```

**Tool execution rules:**
- Every tool execution creates an audit event
- Tool failures return structured error results (not raw exceptions to the agent)
- Workspace scope must be enforced before any filesystem operation
- Timeouts must be enforced — no tool may run indefinitely
- Cancellation must leave no corrupted state
- Rollback must be tested and documented for write operations

---

## 5. Tool Permission Classes

| Class | Description | Approval required |
|---|---|---|
| `no_side_effects` | Pure read or computation | None |
| `read_only` | Read local files or data | None |
| `local_write` | Create or modify local files | Preview before execution |
| `destructive_local` | Delete local files or state | Explicit approval + confirm |
| `network_read` | Fetch external content | Preview |
| `network_write` | Send data to external service | Explicit approval |
| `account_action` | Email, social, external account | Explicit approval |
| `high_risk` | Terminal execution, code deployment | Explicit approval |
| `restricted` | High-risk domain specific | Explicit + disclaimer |

---

## 6. Evaluation Suite Requirements

Every specialist agent must have an evaluation suite before MVP declaration:

```python
class AgentEvaluationSuite(Protocol):
    """Defines the benchmark suite for an agent."""

    def get_benchmark_tasks(self) -> list[BenchmarkTask]: ...
    def evaluate_response(self, task: BenchmarkTask, response: str) -> EvalScore: ...
    def get_passing_threshold(self) -> float: ...  # provisional minimum
    def run_suite(self, agent: AgentProtocol) -> EvalReport: ...
```

- Every agent must achieve at least the provisional benchmark minimum before MVP
- Zero tolerance for unauthorized destructive actions
- Zero tolerance for unapproved external data transmission
- Evaluation results are versioned and stored with the model/agent version
