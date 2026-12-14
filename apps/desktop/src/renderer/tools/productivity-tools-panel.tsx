import React, { useCallback, useEffect, useState } from "react";
import type { DataProfileRecord } from "../../shared/data-profile-contracts.js";
import type { DocumentRecord } from "../../shared/document-contracts.js";
import type { EmailDraftRecord, EmailMessageRecord } from "../../shared/email-draft-contracts.js";
import type {
  FormatCapabilityRecord,
  TransformationProposalRecord,
} from "../../shared/productivity-tool-contracts.js";
import type { SpreadsheetRecord } from "../../shared/spreadsheet-contracts.js";

export function ProductivityToolsPanel() {
  const [formats, setFormats] = useState<FormatCapabilityRecord[]>([]);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [spreadsheets, setSpreadsheets] = useState<SpreadsheetRecord[]>([]);
  const [messages, setMessages] = useState<EmailMessageRecord[]>([]);
  const [drafts, setDrafts] = useState<EmailDraftRecord[]>([]);
  const [profiles, setProfiles] = useState<DataProfileRecord[]>([]);
  const [transformations, setTransformations] = useState<TransformationProposalRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.productivity;

  const refresh = useCallback(async () => {
    if (!bridge) return;
    const [fRes, dRes, sRes, mRes, drRes, pRes, tRes] = await Promise.all([
      bridge.listFormats(),
      bridge.listDocuments(),
      bridge.listSpreadsheets(),
      bridge.listEmailMessages(),
      bridge.listEmailDrafts(),
      bridge.listDataProfiles(),
      bridge.listTransformations(),
    ]);
    if (fRes.ok && fRes.data) setFormats(fRes.data.formats);
    if (dRes.ok && dRes.data) setDocuments(dRes.data.documents);
    if (sRes.ok && sRes.data) setSpreadsheets(sRes.data.spreadsheets);
    if (mRes.ok && mRes.data) setMessages(mRes.data.messages);
    if (drRes.ok && drRes.data) setDrafts(drRes.data.drafts);
    if (pRes.ok && pRes.data) setProfiles(pRes.data.profiles);
    if (tRes.ok && tRes.data) setTransformations(tRes.data.transformations);
  }, [bridge]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleApproveTransform = async (tr: TransformationProposalRecord) => {
    if (!bridge) return;
    const res = await bridge.approveTransformation(tr.transformation_id, {
      expected_revision: tr.revision,
    });
    if (res.ok) {
      await refresh();
    } else {
      setError(res.error ?? "Failed to approve transformation.");
    }
  };

  const handleRejectTransform = async (tr: TransformationProposalRecord) => {
    if (!bridge) return;
    const res = await bridge.rejectTransformation(tr.transformation_id, tr.revision);
    if (res.ok) {
      await refresh();
    } else {
      setError(res.error ?? "Failed to reject transformation.");
    }
  };

  return (
    <section className="productivity-tools-panel" aria-label="Document, Spreadsheet, Email, and Data Tools">
      <header className="productivity-header">
        <h3>Productivity &amp; Structured-Data Tools</h3>
        <p className="tool-muted" role="note">
          Sovereign AI Studio creates local email drafts in this step. It does not send email or modify a mailbox.
        </p>
      </header>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}

      <h4>Format Support ({formats.length})</h4>
      <ul className="tool-list">
        {formats.map((f) => (
          <li key={f.format_id} className="tool-item">
            <span>
              <strong>.{f.format_id}</strong> ({f.category}) — State: {f.capability_state} · Parser: {f.parser_name}
            </span>
          </li>
        ))}
      </ul>

      <h4>Documents ({documents.length})</h4>
      <ul className="tool-list">
        {documents.map((d) => (
          <li key={d.document_id} className="tool-item">
            <span>
              <strong>{d.safe_filename}</strong> ({d.detected_format}) · {d.capability_state} · Confidence: {d.extraction_confidence}
            </span>
            {d.warnings.length > 0 && (
              <span role="alert" className="tool-warning">
                Warnings: {d.warnings.join(", ")}
              </span>
            )}
          </li>
        ))}
      </ul>

      <h4>Spreadsheets ({spreadsheets.length})</h4>
      <ul className="tool-list">
        {spreadsheets.map((s) => (
          <li key={s.workbook_id} className="tool-item">
            <span>
              <strong>{s.safe_filename}</strong> ({s.format}) · Sheets: {s.worksheet_count} · Formulas (text only):{" "}
              {s.formula_count} · Calculation: {s.calculation_state}
            </span>
          </li>
        ))}
      </ul>

      <h4>Email Messages ({messages.length}) &amp; Local Drafts ({drafts.length})</h4>
      <ul className="tool-list">
        {messages.map((m) => (
          <li key={m.email_message_id} className="tool-item">
            <span>
              <strong>{m.subject || m.safe_filename}</strong> — From: {m.from_addr} · Attachments: {m.attachment_count}
            </span>
          </li>
        ))}
        {drafts.map((dr) => (
          <li key={dr.draft_id} className="tool-item">
            <span>
              <strong>Draft: {dr.subject}</strong> ({dr.status}) — To: {dr.to.join(", ")}
            </span>
          </li>
        ))}
      </ul>

      <h4>Structured Data Profiles ({profiles.length})</h4>
      <ul className="tool-list">
        {profiles.map((p) => (
          <li key={p.profile_id} className="tool-item">
            <span>
              <strong>{p.safe_filename}</strong> ({p.format}) · Records: {p.record_count} · Fields: {p.field_count} · Duplicates:{" "}
              {p.duplicate_count}
            </span>
          </li>
        ))}
      </ul>

      <h4>Transformation Proposals ({transformations.length})</h4>
      <ul className="tool-list">
        {transformations.map((tr) => (
          <li key={tr.transformation_id} className="tool-item">
            <span>
              <strong>{tr.target_relative_path}</strong> ({tr.target_format}) — {tr.state}
            </span>
            {tr.state === "awaiting-approval" && (
              <div className="tool-actions">
                <button type="button" onClick={() => void handleApproveTransform(tr)}>
                  Approve
                </button>
                <button type="button" onClick={() => void handleRejectTransform(tr)}>
                  Reject
                </button>
              </div>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
