# Tool, Sandbox, and Plugin Architecture

> **Status:** Blueprint — Phase 1 Step 5

---

## 1. Tool Registry

Every tool available to agents is registered with a manifest. No tool is used without
a registry entry. Agents declare which tools they need; the platform grants or denies.

### Tool Manifest Fields

| Field | Description |
|---|---|
| `tool_id` | Stable unique identifier (e.g., `file.read`, `terminal.sandboxed`) |
| `version` | Tool manifest version |
| `description` | Human-readable description |
| `input_schema` | JSON Schema for input validation |
| `output_schema` | JSON Schema for output contract |
| `permission_class` | See permission classes below |
| `risk_level` | none / low / medium / high / critical |
| `supported_platforms` | windows / macos / linux / all |
| `timeout_seconds` | Maximum execution time before cancellation |
| `cancellation_support` | Whether cancellation mid-execution is supported |
| `rollback_support` | Whether completed action can be rolled back |
| `network_required` | Whether tool needs network access |
| `filesystem_scope` | workspace / declared_paths / read_only / none |
| `approval_required` | none / preview / explicit |
| `audit_required` | Always true |

---

## 2. Permission Classes

| Class | Description | Approval Required | Rollback Available |
|---|---|---|---|
| `no_side_effects` | Read-only, stateless | No | N/A |
| `read_only` | Read local files/data | No | N/A |
| `local_write` | Create or modify local files | Preview required | Yes |
| `destructive_local` | Delete local files or state | Explicit required | Yes (restore) |
| `network_read` | Fetch external content | Preview | No |
| `network_write` | Send data to external service | Explicit required | No |
| `account_action` | Email, social, external account | Explicit required | Limited |
| `high_risk` | Terminal, code execution, deploy | Explicit required | Limited |
| `restricted` | High-risk domain specific | Explicit + disclaimer | Case-by-case |

---

## 3. Tool Approval Flow

```mermaid
flowchart TD
    A["Agent requests tool use\n(toolId, params, workspaceScope)"]
    B["Policy Engine: check permission class\nand agent grant"]
    C{"Permission\nclass?"}
    D["Execute directly\n(no_side_effects / read_only)"]
    E["Show preview to user\n(local_write / network_read)"]
    F["Show detailed\napproval dialog\n(destructive / network_write\n/ account_action / high_risk)"]
    G{"User\ndecision?"}
    H["Execute in Tool Worker\nwith audit record"]
    I["Reject — agent receives\nrejection result"]

    A --> B --> C
    C -->|no_side_effects, read_only| D --> H
    C -->|local_write, network_read| E --> G
    C -->|destructive+| F --> G
    G -->|Approve| H
    G -->|Reject| I
```

---

## 4. Sandboxed Terminal

The terminal tool runs in an isolated subprocess with strict constraints.

**Required sandbox properties:**

| Property | Requirement |
|---|---|
| Working directory | Restricted to declared workspace path |
| Command preview | User sees exact command before execution |
| Command policy | Configurable allowlist or policy evaluation |
| Environment | Filtered — no credential or secret env vars |
| Timeout | Enforced per tool configuration |
| Output limit | Maximum bytes captured |
| Process tree | Terminated completely on cancellation or timeout |
| Network access | Blocked by default; opt-in with explicit approval |
| Audit record | Full command, working directory, exit code, output truncation marker |

**Future hardening:** Container or namespace isolation for higher-risk terminal operations
(planned for Phase 9 security hardening).

---

## 5. File Tools

File tools are split by permission class. Agents declare only what they need.

| Tool ID | Permission Class | Behavior |
|---|---|---|
| `file.read` | `read_only` | Read file contents within workspace |
| `file.create` | `local_write` | Create new file with preview |
| `file.modify` | `local_write` | Edit existing file with diff preview |
| `file.rename` | `local_write` | Rename/move file with preview |
| `file.delete` | `destructive_local` | Delete with explicit approval and restore support |
| `file.restore` | `local_write` | Restore previously deleted/modified file |

---

## 6. Git Tools

Git operations are split by risk level. Push and destructive operations require separate grants.

| Tool ID | Permission Class | Behavior |
|---|---|---|
| `git.status` | `read_only` | Working tree status and diff |
| `git.diff` | `read_only` | Diff between refs |
| `git.log` | `read_only` | Commit history |
| `git.branch_list` | `read_only` | List branches |
| `git.stage` | `local_write` | Stage files with preview |
| `git.commit` | `local_write` | Commit with message — requires approval |
| `git.branch_create` | `local_write` | Create branch |
| `git.merge` | `high_risk` | Merge with explicit approval |
| `git.rebase` | `high_risk` | Rebase with explicit approval |
| `git.reset` | `high_risk` | Reset — requires explicit approval + rollback plan |
| `git.push` | `network_write` | Push to remote — explicit approval |

---

## 7. Plugin Architecture

### Plugin Manifest

```
plugin_manifest = {
  "plugin_id": "example.plugin",
  "version": "1.0.0",
  "publisher": "Example Corp",
  "entry_point": "main.py",
  "capabilities": ["file.read", "research.web"],
  "permissions": ["workspace_read", "network_read"],
  "network_access": ["declared_endpoints_only"],
  "data_access": ["workspace_read"],
  "tool_definitions": [...],
  "ui_contributions": [],
  "supported_platforms": ["windows", "macos", "linux"],
  "minimum_platform_version": "1.0.0",
  "signature_status": "unsigned",
  "update_source": "local_only"
}
```

### Plugin Security Rules

- Plugins must not import backend internals directly
- Plugins run in isolated worker processes (same isolation as tool workers)
- Plugins declare all capabilities upfront — no runtime capability expansion
- Users must explicitly approve each plugin installation
- Plugin capabilities are shown to the user before approval
- Plugin updates require re-approval if capability manifest changes
- Plugins can be disabled or uninstalled independently
- All plugin tool calls go through the standard tool audit pipeline
- Plugin failures must not affect the main platform process

---

## 8. MCP (Model Context Protocol) Integration

MCP-compatible integrations are supported through a controlled adapter layer.
MCP is an optional integration — not required for any core feature.

### MCP Rules

| Rule | Detail |
|---|---|
| MCP servers are not automatically trusted | Each server must be explicitly registered and approved |
| Tool exposure | Every tool exposed by an MCP server is permission-classified before use |
| Schema validation | Tool input/output schemas are validated at integration time |
| Network endpoints | Require user approval for network-accessible servers |
| Lifecycle | MCP server processes have explicit lifecycle management (start/stop) |
| Secret isolation | Secrets for MCP servers stored in OS credential manager, not passed through plugin code |
| Audit | All MCP tool calls appear in the audit log |
| Disable | Each MCP server can be disabled independently |
| Marketplace | No public MCP marketplace required for version 1.0 |

### MCP Boundary Diagram

```mermaid
graph LR
    AG["Agent"]
    TR["Tool Runtime"]
    MCA["MCP Adapter\n(Controlled)"]
    PE["Policy Engine\n(permission check)"]
    MCS["MCP Server\n(approved)"]

    AG --> TR
    TR --> PE
    PE -->|approved| MCA
    MCA --> MCS
    MCS -->|response| MCA
    MCA -->|validated response| TR
    TR -->|tool result| AG
```
