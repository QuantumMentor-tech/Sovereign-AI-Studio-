import React, { useState } from "react";
import type {
  RagCitationRecord,
  RagClaimRecord,
  RagValidationRecord,
} from "../../shared/rag-citation-contracts.js";
import type { RagContextBlockRecord } from "../../shared/rag-context-contracts.js";
import type { RagMode, RagRunRecord } from "../../shared/rag-contracts.js";
import type { RagEvidenceBlockRecord } from "../../shared/rag-evidence-contracts.js";
import type { RagTransferPreviewRecord } from "../../shared/rag-transfer-contracts.js";

export interface RagPanelProps {
  sessionId?: string;
  projectId?: string;
  collectionIds?: string[];
}

export const RagPanel: React.FC<RagPanelProps> = ({
  sessionId = "sess_default",
  projectId = "proj_default",
  collectionIds = [],
}) => {
  const [useKnowledge, setUseKnowledge] = useState(true);
  const [ragMode, setRagMode] = useState<RagMode>("manual");
  const [retrievalMode, setRetrievalMode] = useState<"hybrid" | "keyword" | "vector">("hybrid");
  const [includeMemory, setIncludeMemory] = useState(true);
  const [query, setQuery] = useState("");
  const [activeRun, setActiveRun] = useState<RagRunRecord | null>(null);
  const [answerText, setAnswerText] = useState<string | null>(null);
  const [contextBlocks, setContextBlocks] = useState<RagContextBlockRecord[]>([]);
  const [evidence, setEvidence] = useState<RagEvidenceBlockRecord[]>([]);
  const [claims, setClaims] = useState<RagClaimRecord[]>([]);
  const [citations, setCitations] = useState<RagCitationRecord[]>([]);
  const [validation, setValidation] = useState<RagValidationRecord | null>(null);
  const [transferPreview, setTransferPreview] = useState<RagTransferPreviewRecord | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadRunDetails = async (ragRunId: string) => {
    const bridge = window.sovereign.rag;
    const [evRes, ctxRes, clmRes, citRes, valRes] = await Promise.all([
      bridge.getEvidence(ragRunId),
      bridge.getContext(ragRunId),
      bridge.getClaims(ragRunId),
      bridge.getCitations(ragRunId),
      bridge.getValidation(ragRunId),
    ]);
    if (evRes.ok && evRes.data) setEvidence(evRes.data.evidence);
    if (ctxRes.ok && ctxRes.data) setContextBlocks(ctxRes.data.context_blocks);
    if (clmRes.ok && clmRes.data) setClaims(clmRes.data.claims);
    if (citRes.ok && citRes.data) setCitations(citRes.data.citations);
    if (valRes.ok && valRes.data) setValidation(valRes.data);
  };

  const handlePreviewContext = async () => {
    setError(null);
    const res = await window.sovereign.rag.previewContext({
      user_query: query,
      rag_mode: useKnowledge ? ragMode : "disabled",
      retrieval_mode: retrievalMode,
      session_id: sessionId,
      project_id: projectId,
      selected_collection_ids: collectionIds,
      disable_memory: !includeMemory,
    });
    if (res.ok && res.data) {
      setContextBlocks((res.data.context_blocks as RagContextBlockRecord[]) ?? []);
      setEvidence((res.data.evidence_blocks as RagEvidenceBlockRecord[]) ?? []);
    } else {
      setError(res.error ?? "Context preview failed.");
    }
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setTransferPreview(null);
    const res = await window.sovereign.rag.createRun({
      user_query: query,
      rag_mode: useKnowledge ? ragMode : "disabled",
      retrieval_mode: retrievalMode,
      session_id: sessionId,
      project_id: projectId,
      selected_collection_ids: collectionIds,
      disable_memory: !includeMemory,
      target_kind: ragMode === "automatic-with-approved-external" ? "external" : "local",
      allow_external_transfer: ragMode === "automatic-with-approved-external",
    });
    if (res.ok && res.data) {
      const run = res.data.run as RagRunRecord;
      setActiveRun(run);
      const ans = res.data.answer as { answer?: string } | null;
      setAnswerText(ans?.answer ?? null);
      if (res.data.transfer_preview) {
        setTransferPreview(res.data.transfer_preview as RagTransferPreviewRecord);
      }
      await loadRunDetails(run.rag_run_id);
    } else {
      setError(res.error ?? "RAG generation failed.");
    }
  };

  const handleApproveTransfer = async () => {
    if (!activeRun || !transferPreview) return;
    const res = await window.sovereign.rag.approveExternalTransfer(activeRun.rag_run_id, {
      expected_evidence_digest: transferPreview.evidence_digest,
    });
    if (res.ok && res.data) {
      const run = res.data.run as RagRunRecord;
      setActiveRun(run);
      setTransferPreview(null);
      const ans = res.data.answer as { answer?: string } | null;
      setAnswerText(ans?.answer ?? null);
      await loadRunDetails(run.rag_run_id);
    } else {
      setError(res.error ?? "Transfer approval failed.");
    }
  };

  const handleRejectTransfer = async () => {
    if (!activeRun) return;
    const res = await window.sovereign.rag.rejectExternalTransfer(activeRun.rag_run_id);
    if (res.ok && res.data) {
      setActiveRun(res.data);
      setTransferPreview(null);
    }
  };

  return (
    <section aria-label="Grounded RAG and Context Inspector" style={{ padding: "1rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
      <header>
        <h2>Grounded RAG, Citations &amp; Context Inspector</h2>
        <p role="note">
          Retrieved documents are isolated as untrusted evidence (`untrusted-retrieved`). Citations
          are validated against active source revisions; external transfers require explicit preview approval.
        </p>
      </header>

      <form onSubmit={handleGenerate} style={{ display: "grid", gap: "0.5rem", maxWidth: "700px" }}>
        <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
          <label>
            <input type="checkbox" checked={useKnowledge} onChange={(e) => setUseKnowledge(e.target.checked)} /> Use Knowledge
          </label>
          <label>
            <input type="checkbox" checked={includeMemory} onChange={(e) => setIncludeMemory(e.target.checked)} /> Memory
          </label>
          <label>
            RAG Mode
            <select aria-label="RAG Mode" value={ragMode} onChange={(e) => setRagMode(e.target.value as RagMode)}>
              <option value="disabled">disabled</option>
              <option value="manual">manual</option>
              <option value="automatic-local">automatic-local</option>
              <option value="automatic-with-approved-external">automatic-with-approved-external</option>
            </select>
          </label>
          <label>
            Retrieval Mode
            <select aria-label="Retrieval Mode" value={retrievalMode} onChange={(e) => setRetrievalMode(e.target.value as "hybrid" | "keyword" | "vector")}>
              <option value="hybrid">hybrid</option>
              <option value="keyword">keyword</option>
              <option value="vector">vector</option>
            </select>
          </label>
        </div>
        <textarea aria-label="RAG Query" placeholder="Ask a grounded question..." value={query} onChange={(e) => setQuery(e.target.value)} required />
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <button type="button" onClick={() => void handlePreviewContext()}>Context Preview</button>
          <button type="submit">Generate</button>
        </div>
      </form>

      {error && <div role="alert" style={{ color: "#f87171" }}>{error}</div>}

      {transferPreview && (
        <div role="alertdialog" aria-label="External Transfer Approval" style={{ border: "1px solid #f59e0b", padding: "0.75rem" }}>
          <h3>External Transfer Preview ({transferPreview.provider})</h3>
          <p>
            Sources: {transferPreview.source_count} | Evidence blocks: {transferPreview.evidence_count} | Est. tokens: {transferPreview.approx_tokens} | Est. cost: ${transferPreview.estimated_cost_usd}
          </p>
          <button type="button" onClick={() => void handleApproveTransfer()}>Approve</button>{" "}
          <button type="button" onClick={() => void handleRejectTransfer()}>Reject</button>
        </div>
      )}

      {answerText && (
        <div>
          <h3>Grounded Answer ({activeRun?.state})</h3>
          <pre style={{ whiteSpace: "pre-wrap" }}>{answerText}</pre>
        </div>
      )}

      <div>
        <h3>Context Inspector ({contextBlocks.length} blocks)</h3>
        <ul>
          {contextBlocks.map((b) => (
            <li key={b.context_block_id}>
              [{b.block_type}] {b.source_reference} — trust: {b.trust_level}, tokens: {b.token_estimate}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <h3>Evidence View ({evidence.length})</h3>
        <ul>
          {evidence.map((ev) => (
            <li key={ev.evidence_block_id}>
              {ev.source_title} (rev {ev.source_revision_id}, {ev.freshness_state}, injection: {ev.injection_state}, {ev.included ? "Included" : `Excluded: ${ev.exclusion_reason}`})
            </li>
          ))}
        </ul>
      </div>

      <div>
        <h3>Citation View ({citations.length} citations, {claims.length} claims)</h3>
        {validation && <p>Validation: {validation.valid ? "Valid" : "Warnings/Errors"} | Unsupported claims: {validation.unsupported_claim_count}</p>}
        <ul>
          {citations.map((c) => (
            <li key={c.citation_id}>
              [{c.citation_label}] {c.source_title} (rev {c.source_revision_id}, {c.freshness_state})
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
};
