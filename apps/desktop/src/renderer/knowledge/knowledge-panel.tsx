import React, { useCallback, useEffect, useState } from "react";
import type { KnowledgeCollectionRecord } from "../../shared/knowledge-collection-contracts.js";
import type { IngestionJobRecord } from "../../shared/knowledge-ingestion-contracts.js";
import type {
  KnowledgeRevisionRecord,
  KnowledgeSectionRecord,
  KnowledgeTableRecord,
} from "../../shared/knowledge-revision-contracts.js";
import type { KnowledgeSourceRecord } from "../../shared/knowledge-source-contracts.js";

export type KnowledgeSectionTab =
  | "Collections"
  | "Sources"
  | "Ingestion Jobs"
  | "Revisions"
  | "Sections"
  | "Tables"
  | "Provenance"
  | "Exports"
  | "Privacy and Retention";

const TABS: KnowledgeSectionTab[] = [
  "Collections",
  "Sources",
  "Ingestion Jobs",
  "Revisions",
  "Sections",
  "Tables",
  "Provenance",
  "Exports",
  "Privacy and Retention",
];

export interface KnowledgePanelProps {
  projectId?: string;
}

export const KnowledgePanel: React.FC<KnowledgePanelProps> = ({ projectId = "proj_default" }) => {
  const [activeTab, setActiveTab] = useState<KnowledgeSectionTab>("Collections");
  const [collections, setCollections] = useState<KnowledgeCollectionRecord[]>([]);
  const [selectedCollectionId, setSelectedCollectionId] = useState<string>("");
  const [sources, setSources] = useState<KnowledgeSourceRecord[]>([]);
  const [jobs, setJobs] = useState<IngestionJobRecord[]>([]);
  const [revisions, setRevisions] = useState<KnowledgeRevisionRecord[]>([]);
  const [sections, setSections] = useState<KnowledgeSectionRecord[]>([]);
  const [tables, setTables] = useState<KnowledgeTableRecord[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const [newName, setNewName] = useState("");
  const [newScope, setNewScope] = useState<"project" | "private-user">("project");
  const [manualTitle, setManualTitle] = useState("notes.md");
  const [manualText, setManualText] = useState("");

  const loadCollections = useCallback(async () => {
    const bridge = window.sovereign?.knowledge;
    if (!bridge) return;
    setError(null);
    const [cRes, jRes] = await Promise.all([bridge.listCollections(), bridge.listIngestionJobs()]);
    if (cRes.ok && cRes.data) {
      setCollections(cRes.data.collections);
      if (!selectedCollectionId && cRes.data.collections.length > 0) {
        setSelectedCollectionId(cRes.data.collections[0].knowledge_collection_id);
      }
    }
    if (jRes.ok && jRes.data) setJobs(jRes.data.jobs);
    if (!cRes.ok && cRes.error) setError(cRes.error);
  }, [selectedCollectionId]);

  const loadSources = useCallback(async (colId: string) => {
    if (!colId || !window.sovereign?.knowledge) return;
    const sRes = await window.sovereign.knowledge.listSources(colId);
    if (sRes.ok && sRes.data) setSources(sRes.data.sources);
  }, []);

  useEffect(() => {
    void loadCollections();
  }, [loadCollections]);

  useEffect(() => {
    if (selectedCollectionId) void loadSources(selectedCollectionId);
  }, [selectedCollectionId, loadSources]);

  const handleCreateCollection = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const res = await window.sovereign.knowledge.createCollection({
      name: newName,
      scope: newScope,
      project_id: newScope === "project" ? projectId : null,
    });
    if (res.ok && res.data) {
      setNewName("");
      setSelectedCollectionId(res.data.knowledge_collection_id);
      setStatusMsg(`Created collection ${res.data.name}.`);
      await loadCollections();
    } else {
      setError(res.error ?? "Failed to create collection.");
    }
  };

  const handleRegisterManual = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCollectionId) return;
    setError(null);
    const reg = await window.sovereign.knowledge.registerSource(selectedCollectionId, {
      source_type: "manual-text",
      safe_name: manualTitle,
      manual_text: manualText,
      declared_format: "md",
    });
    if (reg.ok && reg.data) {
      setStatusMsg(`Registered ${reg.data.source.safe_name} (${reg.data.source.duplicate_state}).`);
      await loadSources(selectedCollectionId);
    } else {
      setError(reg.error ?? "Source registration failed.");
    }
  };

  const handleSelectLocalFile = async () => {
    if (!selectedCollectionId) return;
    const sel = await window.sovereign.knowledge.selectLocalSource();
    if (sel.ok && sel.data) {
      setStatusMsg(
        `Selected ${sel.data.safe_filename} (${sel.data.detected_format}, ${sel.data.size_bytes} bytes). Ready to register.`
      );
    }
  };

  const handleInspectRevisions = async (sourceId: string) => {
    const rRes = await window.sovereign.knowledge.listRevisions(sourceId);
    if (rRes.ok && rRes.data) {
      setRevisions(rRes.data.revisions);
      if (rRes.data.revisions.length > 0) {
        const revId = rRes.data.revisions[0].source_revision_id;
        const [secRes, tblRes] = await Promise.all([
          window.sovereign.knowledge.listSections(revId),
          window.sovereign.knowledge.listTables(revId),
        ]);
        if (secRes.ok && secRes.data) setSections(secRes.data.sections);
        if (tblRes.ok && tblRes.data) setTables(tblRes.data.tables);
      }
      setActiveTab("Revisions");
    }
  };

  return (
    <section aria-label="Local Knowledge Collections" style={{ padding: "1rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
      <header>
        <h2>Local Knowledge Collections &amp; Ingestion</h2>
        <p role="note">
          Local-only document ingestion. Private filesystem paths remain hidden from the renderer,
          active content and macros are blocked, and no embeddings or RAG indexes are created yet.
        </p>
      </header>

      <nav aria-label="Knowledge Sections" style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
        {TABS.map((t) => (
          <button key={t} type="button" aria-pressed={activeTab === t} onClick={() => setActiveTab(t)}>
            {t}
          </button>
        ))}
      </nav>

      {error && <div role="alert" style={{ color: "#f87171" }}>{error}</div>}
      {statusMsg && <div role="status">{statusMsg}</div>}

      {activeTab === "Collections" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <form onSubmit={handleCreateCollection} style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
            <input aria-label="Collection Name" placeholder="Collection name" value={newName} onChange={(e) => setNewName(e.target.value)} required />
            <select aria-label="Collection Scope" value={newScope} onChange={(e) => setNewScope(e.target.value as "project" | "private-user")}>
              <option value="project">project</option>
              <option value="private-user">private-user</option>
            </select>
            <button type="submit">Create Collection</button>
          </form>

          <table>
            <caption>Knowledge Collections</caption>
            <thead>
              <tr>
                <th>Name</th>
                <th>Scope</th>
                <th>Status</th>
                <th>Sources</th>
                <th>Sections</th>
                <th>Tables</th>
              </tr>
            </thead>
            <tbody>
              {collections.map((c) => (
                <tr key={c.knowledge_collection_id}>
                  <td>
                    <button type="button" onClick={() => setSelectedCollectionId(c.knowledge_collection_id)}>
                      {c.name}
                    </button>
                  </td>
                  <td>{c.scope}</td>
                  <td>{c.status}</td>
                  <td>{c.source_count}</td>
                  <td>{c.section_count}</td>
                  <td>{c.table_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === "Sources" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          <div style={{ display: "flex", gap: "0.5rem" }}>
            <button type="button" onClick={() => void handleSelectLocalFile()}>
              Select Local File
            </button>
          </div>
          <form onSubmit={handleRegisterManual} style={{ display: "grid", gap: "0.5rem", maxWidth: "600px" }}>
            <label>
              Safe Filename
              <input aria-label="Safe Filename" value={manualTitle} onChange={(e) => setManualTitle(e.target.value)} required />
            </label>
            <label>
              Manual Content
              <textarea aria-label="Manual Content" value={manualText} onChange={(e) => setManualText(e.target.value)} required />
            </label>
            <button type="submit">Register Source</button>
          </form>
          <ul>
            {sources.map((s) => (
              <li key={s.source_id}>
                <strong>{s.safe_name}</strong> ({s.detected_format}, {s.status}, {s.duplicate_state})
                {" "}
                <button type="button" onClick={() => void handleInspectRevisions(s.source_id)}>
                  Revisions
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {activeTab === "Ingestion Jobs" && (
        <ul>
          {jobs.map((j) => (
            <li key={j.job_id}>
              {j.job_id} — {j.state} ({j.current_stage}) — sections: {j.sections_extracted}, tables: {j.tables_extracted}
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Revisions" && (
        <ul>
          {revisions.map((r) => (
            <li key={r.source_revision_id}>
              Rev {r.revision_number} ({r.format}, {r.ingestion_state})
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Sections" && (
        <ul>
          {sections.map((sec) => (
            <li key={sec.knowledge_section_id}>
              <h4>{sec.heading || sec.section_type}</h4>
              <pre style={{ maxHeight: "160px", overflow: "auto" }}>{sec.normalized_text}</pre>
            </li>
          ))}
        </ul>
      )}

      {activeTab === "Tables" && (
        <div>
          {tables.map((t) => (
            <table key={t.knowledge_table_id}>
              <caption>{t.title} ({t.row_count} rows)</caption>
              <thead>
                <tr>{t.column_headers.map((h, i) => <th key={i}>{h}</th>)}</tr>
              </thead>
              <tbody>
                {t.preview_rows.map((r, ri) => (
                  <tr key={ri}>{r.map((c, ci) => <td key={ci}>{c}</td>)}</tr>
                ))}
              </tbody>
            </table>
          ))}
        </div>
      )}

      {activeTab === "Provenance" && (
        <p>Every normalized section and table preserves source revision ID, digest prefix, and citation locator.</p>
      )}

      {activeTab === "Exports" && (
        <div>
          <button
            type="button"
            disabled={!selectedCollectionId}
            onClick={() => void window.sovereign.knowledge.exportCollection(selectedCollectionId, { use_dialog: true })}
          >
            Export .sovknowledge Archive
          </button>
        </div>
      )}

      {activeTab === "Privacy and Retention" && (
        <p>All parsing runs locally. Original user files are never deleted on source removal or collection deletion.</p>
      )}
    </section>
  );
};
