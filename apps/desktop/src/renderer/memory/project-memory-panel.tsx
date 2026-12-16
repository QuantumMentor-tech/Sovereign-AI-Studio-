import React, { useCallback, useEffect, useState } from "react";
import type { ProjectArchitectureDecisionRecord } from "../../shared/project-decision-contracts.js";
import type {
  ProjectMemoryConflictRecord,
  ProjectMemoryItemRecord,
  ProjectMemoryScopeType,
  ProjectMemorySettings,
  ProjectMemoryUseRecord,
} from "../../shared/project-memory-contracts.js";

export type ProjectMemoryTab =
  | "Overview"
  | "Memory"
  | "Architecture Decisions"
  | "Rules and Constraints"
  | "Commands and Workflows"
  | "Files and Artifacts"
  | "Known Limitations"
  | "Open Questions"
  | "Conflicts"
  | "Context Use"
  | "Import and Export";

const TABS: ProjectMemoryTab[] = [
  "Overview",
  "Memory",
  "Architecture Decisions",
  "Rules and Constraints",
  "Commands and Workflows",
  "Files and Artifacts",
  "Known Limitations",
  "Open Questions",
  "Conflicts",
  "Context Use",
  "Import and Export",
];

export interface ProjectMemoryPanelProps {
  projectId: string;
  workspaceId?: string;
  repositoryId?: string;
}

export const ProjectMemoryPanel: React.FC<ProjectMemoryPanelProps> = ({
  projectId,
  workspaceId,
  repositoryId,
}) => {
  const [activeTab, setActiveTab] = useState<ProjectMemoryTab>("Overview");
  const [settings, setSettings] = useState<ProjectMemorySettings | null>(null);
  const [items, setItems] = useState<ProjectMemoryItemRecord[]>([]);
  const [decisions, setDecisions] = useState<ProjectArchitectureDecisionRecord[]>([]);
  const [conflicts, setConflicts] = useState<ProjectMemoryConflictRecord[]>([]);
  const [useRecords, setUseRecords] = useState<ProjectMemoryUseRecord[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [exportText, setExportText] = useState<string | null>(null);

  const [newCategory, setNewCategory] = useState("project-goal");
  const [newScope, setNewScope] = useState<ProjectMemoryScopeType>("project");
  const [newTitle, setNewTitle] = useState("");
  const [newSummary, setNewSummary] = useState("");

  const [adrTitle, setAdrTitle] = useState("");
  const [adrContext, setAdrContext] = useState("");
  const [adrDecision, setAdrDecision] = useState("");

  const loadAll = useCallback(async () => {
    const bridge = window.sovereign?.projectMemory;
    if (!bridge) return;
    setError(null);
    const [sRes, iRes, dRes, cRes, uRes] = await Promise.all([
      bridge.getSettings(projectId),
      bridge.listItems(projectId),
      bridge.listDecisions(projectId),
      bridge.listConflicts(projectId, "open"),
      bridge.listUseRecords(projectId),
    ]);
    if (sRes.ok && sRes.data) setSettings(sRes.data);
    if (iRes.ok && iRes.data) setItems(iRes.data.items);
    if (dRes.ok && dRes.data) setDecisions(dRes.data.decisions);
    if (cRes.ok && cRes.data) setConflicts(cRes.data.conflicts);
    if (uRes.ok && uRes.data) setUseRecords(uRes.data.records);
    if (!iRes.ok && iRes.error) setError(iRes.error);
  }, [projectId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const handleCreateMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const res = await window.sovereign.projectMemory.createItem(projectId, {
      scope_type: newScope,
      workspace_id: newScope === "project" ? null : workspaceId ?? null,
      repository_id: newScope === "repository" ? repositoryId ?? null : null,
      category: newCategory,
      title: newTitle,
      safe_summary: newSummary,
    });
    if (res.ok) {
      setNewTitle("");
      setNewSummary("");
      await loadAll();
    } else {
      setError(res.error ?? "Failed to create project memory.");
    }
  };

  const handleCreateDecision = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const res = await window.sovereign.projectMemory.createDecision(projectId, {
      scope_type: "project",
      title: adrTitle,
      context: adrContext,
      decision: adrDecision,
      status: "accepted",
    });
    if (res.ok) {
      setAdrTitle("");
      setAdrContext("");
      setAdrDecision("");
      await loadAll();
    } else {
      setError(res.error ?? "Failed to create architecture decision.");
    }
  };

  const handleExport = async (fmt: "json" | "markdown") => {
    const res = await window.sovereign.projectMemory.exportProjectMemory(projectId, fmt);
    if (res.ok && res.data) setExportText(res.data.content);
    else setError(res.error ?? "Export failed.");
  };

  const filterBy = (cats: string[]) => items.filter((it) => cats.includes(it.category));

  return (
    <section aria-label="Project and Workspace Memory" style={{ padding: "1rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
      <header>
        <h2>Project &amp; Workspace Memory ({projectId})</h2>
        <p role="note">
          Strictly scoped to project {projectId}. Never scans files automatically, never creates
          embeddings or RAG, and never weakens core Sovereign security policy.
        </p>
      </header>

      <nav aria-label="Project Memory Sections" style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        {TABS.map((tab) => (
          <button
            key={tab}
            type="button"
            aria-pressed={activeTab === tab}
            onClick={() => setActiveTab(tab)}
          >
            {tab}
          </button>
        ))}
      </nav>

      {error && <div role="alert" style={{ color: "#f87171" }}>{error}</div>}

      {activeTab === "Overview" && (
        <div>
          <h3>Overview</h3>
          <p>Active items: {items.length} | Architecture decisions: {decisions.length} | Open conflicts: {conflicts.length}</p>
          {settings && (
            <p>
              Budget cap: {Math.round(settings.project_budget_ratio * 100)}% project /{" "}
              {Math.round(settings.combined_budget_ratio * 100)}% combined
            </p>
          )}
        </div>
      )}

      {activeTab === "Memory" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <form onSubmit={handleCreateMemory} style={{ display: "grid", gap: "0.5rem", maxWidth: "600px" }}>
            <label>
              Scope
              <select aria-label="Scope" value={newScope} onChange={(e) => setNewScope(e.target.value as ProjectMemoryScopeType)}>
                <option value="project">project</option>
                <option value="workspace">workspace</option>
                <option value="repository">repository</option>
              </select>
            </label>
            <label>
              Category
              <select aria-label="Category" value={newCategory} onChange={(e) => setNewCategory(e.target.value)}>
                <option value="project-goal">project-goal</option>
                <option value="technology-choice">technology-choice</option>
                <option value="coding-convention">coding-convention</option>
                <option value="security-rule">security-rule</option>
                <option value="do-not-change-rule">do-not-change-rule</option>
                <option value="approved-command">approved-command</option>
                <option value="known-limitation">known-limitation</option>
                <option value="open-question">open-question</option>
              </select>
            </label>
            <label>
              Title
              <input aria-label="Title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} required />
            </label>
            <label>
              Summary
              <textarea aria-label="Summary" value={newSummary} onChange={(e) => setNewSummary(e.target.value)} required />
            </label>
            <button type="submit">Save Project Memory</button>
          </form>

          <table>
            <caption>Project Memory Items</caption>
            <thead>
              <tr>
                <th>Title</th>
                <th>Scope</th>
                <th>Category</th>
                <th>Staleness</th>
                <th>Summary</th>
              </tr>
            </thead>
            <tbody>
              {items.map((it) => (
                <tr key={it.project_memory_id}>
                  <td>{it.title}</td>
                  <td>{it.scope_type}</td>
                  <td>{it.category}</td>
                  <td>{it.staleness_state}</td>
                  <td>{it.safe_summary}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === "Architecture Decisions" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <form onSubmit={handleCreateDecision} style={{ display: "grid", gap: "0.5rem", maxWidth: "600px" }}>
            <label>
              Decision Title
              <input aria-label="Decision Title" value={adrTitle} onChange={(e) => setAdrTitle(e.target.value)} required />
            </label>
            <label>
              Context
              <textarea aria-label="Decision Context" value={adrContext} onChange={(e) => setAdrContext(e.target.value)} required />
            </label>
            <label>
              Decision
              <textarea aria-label="Decision Statement" value={adrDecision} onChange={(e) => setAdrDecision(e.target.value)} required />
            </label>
            <button type="submit">Record Accepted Decision</button>
          </form>
          <ul>
            {decisions.map((d) => (
              <li key={d.decision_id}>
                <strong>{d.title}</strong> [{d.status}] (rev {d.revision}) — {d.decision}
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === "Rules and Constraints" && (
        <ul>
          {filterBy(["security-rule", "privacy-rule", "do-not-change-rule", "ui-ux-rule", "deployment-rule"]).map((it) => (
            <li key={it.project_memory_id}>[{it.category}] {it.title}: {it.safe_summary}</li>
          ))}
        </ul>
      )}

      {activeTab === "Commands and Workflows" && (
        <ul>
          {filterBy(["approved-command", "build-instruction", "test-instruction", "workflow-rule"]).map((it) => (
            <li key={it.project_memory_id}>[{it.category}] {it.title}: {it.safe_summary}</li>
          ))}
        </ul>
      )}

      {activeTab === "Files and Artifacts" && (
        <ul>
          {filterBy(["file-role", "directory-role", "artifact-reference", "repository-reference"]).map((it) => (
            <li key={it.project_memory_id} style={{ overflowX: "auto" }}>
              [{it.category}] {it.title} ({it.staleness_state}): {it.safe_summary}
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Known Limitations" && (
        <ul>
          {filterBy(["known-limitation"]).map((it) => (
            <li key={it.project_memory_id}>{it.title}: {it.safe_summary}</li>
          ))}
        </ul>
      )}

      {activeTab === "Open Questions" && (
        <ul>
          {filterBy(["open-question"]).map((it) => (
            <li key={it.project_memory_id}>{it.title}: {it.safe_summary}</li>
          ))}
        </ul>
      )}

      {activeTab === "Conflicts" && (
        <ul>
          {conflicts.map((c) => (
            <li key={c.conflict_id}>[{c.conflict_type}] {c.reason} ({c.resolution_state})</li>
          ))}
        </ul>
      )}

      {activeTab === "Context Use" && (
        <ul>
          {useRecords.map((u) => (
            <li key={u.project_memory_use_id}>
              {u.project_memory_id} ({u.staleness_state}, {u.token_estimate} tokens, {u.selection_reason})
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Import and Export" && (
        <div>
          <button type="button" onClick={() => void handleExport("json")}>Export JSON</button>{" "}
          <button type="button" onClick={() => void handleExport("markdown")}>Export Markdown</button>
          {exportText && <pre>{exportText}</pre>}
        </div>
      )}
    </section>
  );
};
