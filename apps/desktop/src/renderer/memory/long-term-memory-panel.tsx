import React, { useCallback, useEffect, useState } from "react";
import type {
  LongTermMemoryCategory,
  LongTermMemoryConflictRecord,
  LongTermMemoryContextEligibility,
  LongTermMemoryExpirationPolicy,
  LongTermMemoryItemRecord,
  LongTermMemoryScope,
  LongTermMemorySensitivity,
  LongTermMemorySettings,
} from "../../shared/long-term-memory-contracts.js";
import type { LongTermMemoryUseRecord } from "../../shared/memory-use-contracts.js";

const CATEGORIES: LongTermMemoryCategory[] = [
  "user-preference",
  "communication-preference",
  "workflow-preference",
  "stable-goal",
  "reusable-constraint",
  "tool-preference",
  "model-preference",
  "provider-preference",
  "accessibility-preference",
  "output-format-preference",
  "personal-note",
];

export interface LongTermMemoryPanelProps {
  userProfileId?: string;
}

export const LongTermMemoryPanel: React.FC<LongTermMemoryPanelProps> = ({
  userProfileId = "default",
}) => {
  const [settings, setSettings] = useState<LongTermMemorySettings | null>(null);
  const [items, setItems] = useState<LongTermMemoryItemRecord[]>([]);
  const [conflicts, setConflicts] = useState<LongTermMemoryConflictRecord[]>([]);
  const [useRecords, setUseRecords] = useState<LongTermMemoryUseRecord[]>([]);
  const [search, setSearch] = useState("");
  const [categoryFilter, setCategoryFilter] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const [newCategory, setNewCategory] = useState<LongTermMemoryCategory>("communication-preference");
  const [newScope, setNewScope] = useState<LongTermMemoryScope>("global");
  const [newScopeTarget, setNewScopeTarget] = useState("");
  const [newTitle, setNewTitle] = useState("");
  const [newStatement, setNewStatement] = useState("");
  const [newSensitivity, setNewSensitivity] = useState<LongTermMemorySensitivity>("internal");
  const [newEligibility, setNewEligibility] = useState<LongTermMemoryContextEligibility>("automatic");
  const [newPriority, setNewPriority] = useState<number>(3);
  const [newExpiration, setNewExpiration] = useState<LongTermMemoryExpirationPolicy>("never");

  const [exportOutput, setExportOutput] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    const bridge = window.sovereign?.longTermMemory;
    if (!bridge) return;
    setError(null);
    const [sRes, iRes, cRes, uRes] = await Promise.all([
      bridge.getSettings(userProfileId),
      bridge.listItems(userProfileId, {
        search: search || undefined,
        category: categoryFilter || undefined,
      }),
      bridge.listConflicts(userProfileId, "open"),
      bridge.listUseRecords({ user_profile_id: userProfileId }),
    ]);
    if (sRes.ok && sRes.data) setSettings(sRes.data);
    if (iRes.ok && iRes.data) setItems(iRes.data.items);
    if (cRes.ok && cRes.data) setConflicts(cRes.data.conflicts);
    if (uRes.ok && uRes.data) setUseRecords(uRes.data.records);
    if (!iRes.ok && iRes.error) setError(iRes.error);
  }, [userProfileId, search, categoryFilter]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleToggleAutoContext = async () => {
    if (!settings) return;
    const res = await window.sovereign.longTermMemory.updateSettings({
      user_profile_id: userProfileId,
      automatic_context_use: !settings.automatic_context_use,
    });
    if (res.ok && res.data) {
      setSettings(res.data);
      setStatusMessage("Updated long-term memory context setting.");
    } else if (res.error) {
      setError(res.error);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setStatusMessage(null);
    const res = await window.sovereign.longTermMemory.createItem({
      user_profile_id: userProfileId,
      category: newCategory,
      scope: newScope,
      scope_target: newScope === "global" ? null : newScopeTarget.trim() || null,
      title: newTitle,
      statement: newStatement,
      sensitivity_category: newSensitivity,
      context_eligibility: newEligibility,
      priority: newPriority,
      expiration_policy: newExpiration,
    });
    if (res.ok) {
      setNewTitle("");
      setNewStatement("");
      setStatusMessage("Long-term memory saved locally.");
      await loadAll();
    } else {
      setError(res.error ?? "Failed to create long-term memory.");
    }
  };

  const handleArchive = async (item: LongTermMemoryItemRecord) => {
    const res = await window.sovereign.longTermMemory.archiveItem(
      item.long_term_memory_id,
      item.revision
    );
    if (res.ok) await loadAll();
    else setError(res.error ?? "Failed to archive item.");
  };

  const handleDelete = async (item: LongTermMemoryItemRecord) => {
    const res = await window.sovereign.longTermMemory.deleteItem(
      item.long_term_memory_id,
      item.revision
    );
    if (res.ok) await loadAll();
    else setError(res.error ?? "Failed to delete item.");
  };

  const handleResolveConflict = async (
    conflict: LongTermMemoryConflictRecord,
    resolutionState: "resolved-keep-a" | "resolved-keep-b" | "resolved-keep-both"
  ) => {
    const res = await window.sovereign.longTermMemory.resolveConflict(conflict.conflict_id, {
      resolution_state: resolutionState,
      resolution_note: "Resolved by user in UI",
    });
    if (res.ok) await loadAll();
    else setError(res.error ?? "Failed to resolve conflict.");
  };

  const handleExport = async (format: "json" | "markdown") => {
    const res = await window.sovereign.longTermMemory.exportMemories(userProfileId, format);
    if (res.ok && res.data) setExportOutput(res.data.content);
    else setError(res.error ?? "Export failed.");
  };

  return (
    <section
      aria-label="Long-Term Memory Manager"
      style={{ display: "flex", flexDirection: "column", gap: "1rem", padding: "1rem" }}
    >
      <header>
        <h2>Long-Term Memory &amp; User Profile</h2>
        <p role="note">
          Local-only, user-controlled cross-session memory. Credentials, secrets, and hidden reasoning
          are blocked; memories are never uploaded or used to train models.
        </p>
      </header>

      {error && (
        <div role="alert" style={{ color: "#f87171" }}>
          {error}
        </div>
      )}
      {statusMessage && <div role="status">{statusMessage}</div>}

      {settings && (
        <div style={{ display: "flex", gap: "1rem", alignItems: "center", flexWrap: "wrap" }}>
          <label>
            <input
              type="checkbox"
              checked={settings.automatic_context_use}
              onChange={handleToggleAutoContext}
            />{" "}
            Allow automatic context inclusion (max {Math.round(settings.default_budget_ratio * 100)}% budget)
          </label>
          <button type="button" onClick={() => void handleExport("json")}>
            Export JSON
          </button>
          <button type="button" onClick={() => void handleExport("markdown")}>
            Export Markdown
          </button>
        </div>
      )}

      <form onSubmit={handleCreate} style={{ display: "grid", gap: "0.5rem", maxWidth: "640px" }}>
        <h3>Add Long-Term Memory</h3>
        <label>
          Category
          <select
            aria-label="Category"
            value={newCategory}
            onChange={(e) => setNewCategory(e.target.value as LongTermMemoryCategory)}
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <label>
          Scope
          <select
            aria-label="Scope"
            value={newScope}
            onChange={(e) => setNewScope(e.target.value as LongTermMemoryScope)}
          >
            <option value="global">global</option>
            <option value="domain">domain</option>
            <option value="agent">agent</option>
            <option value="tool-category">tool-category</option>
          </select>
        </label>
        {newScope !== "global" && (
          <label>
            Scope Target
            <input
              aria-label="Scope Target"
              value={newScopeTarget}
              onChange={(e) => setNewScopeTarget(e.target.value)}
            />
          </label>
        )}
        <label>
          Title
          <input
            aria-label="Title"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            required
          />
        </label>
        <label>
          Statement
          <textarea
            aria-label="Statement"
            value={newStatement}
            onChange={(e) => setNewStatement(e.target.value)}
            required
          />
        </label>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <label>
            Sensitivity
            <select
              aria-label="Sensitivity"
              value={newSensitivity}
              onChange={(e) => setNewSensitivity(e.target.value as LongTermMemorySensitivity)}
            >
              <option value="public">public</option>
              <option value="internal">internal</option>
              <option value="personal">personal</option>
              <option value="confidential">confidential</option>
              <option value="restricted">restricted</option>
            </select>
          </label>
          <label>
            Context Eligibility
            <select
              aria-label="Context Eligibility"
              value={newEligibility}
              onChange={(e) => setNewEligibility(e.target.value as LongTermMemoryContextEligibility)}
            >
              <option value="automatic">automatic</option>
              <option value="manual-only">manual-only</option>
              <option value="never">never</option>
            </select>
          </label>
          <label>
            Priority
            <input
              aria-label="Priority"
              type="number"
              min={1}
              max={5}
              value={newPriority}
              onChange={(e) => setNewPriority(Number(e.target.value))}
            />
          </label>
          <label>
            Expiration
            <select
              aria-label="Expiration"
              value={newExpiration}
              onChange={(e) => setNewExpiration(e.target.value as LongTermMemoryExpirationPolicy)}
            >
              <option value="never">never</option>
              <option value="30-days">30-days</option>
              <option value="90-days">90-days</option>
              <option value="180-days">180-days</option>
              <option value="1-year">1-year</option>
            </select>
          </label>
        </div>
        <button type="submit">Save Long-Term Memory</button>
      </form>

      <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        <input
          aria-label="Search memories"
          placeholder="Search memories..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select
          aria-label="Filter by category"
          value={categoryFilter}
          onChange={(e) => setCategoryFilter(e.target.value)}
        >
          <option value="">All categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <div>
        <h3>Saved Memories ({items.length})</h3>
        <ul>
          {items.map((item) => (
            <li key={item.long_term_memory_id} style={{ marginBottom: "0.75rem" }}>
              <strong>[{item.category}] {item.title}</strong> (rev {item.revision}, priority{" "}
              {item.priority}, {item.context_eligibility}, {item.status})
              <div>{item.statement}</div>
              <div style={{ display: "flex", gap: "0.5rem", marginTop: "0.25rem" }}>
                <button type="button" onClick={() => void handleArchive(item)}>
                  Archive
                </button>
                <button type="button" onClick={() => void handleDelete(item)}>
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      </div>

      {conflicts.length > 0 && (
        <div>
          <h3>Open Conflicts ({conflicts.length})</h3>
          <ul>
            {conflicts.map((c) => (
              <li key={c.conflict_id}>
                <span>{c.reason}</span>
                <div style={{ display: "flex", gap: "0.5rem" }}>
                  <button type="button" onClick={() => void handleResolveConflict(c, "resolved-keep-a")}>
                    Keep First
                  </button>
                  <button type="button" onClick={() => void handleResolveConflict(c, "resolved-keep-b")}>
                    Keep Second
                  </button>
                  <button type="button" onClick={() => void handleResolveConflict(c, "resolved-keep-both")}>
                    Keep Both
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div>
        <h3>Recent Memory Use Records ({useRecords.length})</h3>
        <ul>
          {useRecords.slice(0, 10).map((u) => (
            <li key={u.use_record_id}>
              Session {u.session_id} — {u.long_term_memory_id} (rev {u.memory_revision}, {u.estimated_tokens} tokens, {u.selection_reason})
            </li>
          ))}
        </ul>
      </div>

      {exportOutput && (
        <div>
          <h3>Sanitized Export</h3>
          <pre>{exportOutput}</pre>
        </div>
      )}
    </section>
  );
};
