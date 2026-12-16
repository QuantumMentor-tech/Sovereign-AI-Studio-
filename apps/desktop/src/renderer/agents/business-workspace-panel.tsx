import React, { useState } from "react";
import type { BusinessActionItem } from "../../shared/business-action-item-contracts.js";
import type { BusinessDocumentRecord } from "../../shared/business-document-contracts.js";
import type { BusinessEmailDraftRecord } from "../../shared/business-email-contracts.js";

export type BusinessTab =
  | "Email Drafts"
  | "Meetings"
  | "Action Items"
  | "Business Documents"
  | "Stakeholders"
  | "Recipients"
  | "Reviews"
  | "Exports"
  | "Settings";

const TABS: BusinessTab[] = [
  "Email Drafts",
  "Meetings",
  "Action Items",
  "Business Documents",
  "Stakeholders",
  "Recipients",
  "Reviews",
  "Exports",
  "Settings",
];

export interface BusinessWorkspacePanelProps {
  enabled: boolean;
  emailDraft?: BusinessEmailDraftRecord | null;
  actionItems?: BusinessActionItem[];
  document?: BusinessDocumentRecord | null;
  onToggleEnabled?: (nextEnabled: boolean) => void;
  onConfirmActionItem?: (actionItemId: string) => Promise<void>;
}

export const BusinessWorkspacePanel: React.FC<BusinessWorkspacePanelProps> = ({
  enabled,
  emailDraft = null,
  actionItems = [],
  document = null,
  onToggleEnabled,
  onConfirmActionItem,
}) => {
  const [activeTab, setActiveTab] = useState<BusinessTab>("Email Drafts");

  return (
    <section
      aria-label="Sovereign Business Workspace"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">
            Sovereign Business and Email Agent
          </h2>
          <p className="text-xs text-zinc-400">
            Local-first business drafts &amp; documents · No mailbox connection
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="business-agent-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Business Agent" : "Enable Business Agent"}
            </button>
          )}
        </div>
      </header>

      <nav aria-label="Business Workspace Sections" className="flex flex-wrap gap-1.5">
        {TABS.map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => setActiveTab(tab)}
            className={`rounded px-2.5 py-1 text-xs font-medium focus:outline-none focus:ring-2 focus:ring-zinc-400 ${
              activeTab === tab
                ? "bg-zinc-100 text-zinc-950"
                : "border border-zinc-800 bg-zinc-900 text-zinc-300 hover:bg-zinc-800"
            }`}
          >
            {tab}
          </button>
        ))}
      </nav>

      <div className="rounded border border-zinc-800 bg-zinc-900/60 p-3 text-sm">
        {activeTab === "Email Drafts" && (
          <div className="flex flex-col gap-2 text-xs">
            <p className="rounded border border-zinc-700 bg-zinc-950 p-2 text-zinc-300">
              Sovereign AI Studio prepares local drafts only. It does not connect to a
              mailbox or send email in this step.
            </p>
            {emailDraft ? (
              <div className="flex flex-col gap-1 rounded border border-zinc-700 bg-zinc-950 p-2">
                <div className="font-semibold">
                  [{emailDraft.draft_type}] {emailDraft.subject}
                </div>
                <div>
                  To: {emailDraft.to.map((r) => r.email_address).join(", ") || "None"}
                </div>
                {emailDraft.bcc.length > 0 && (
                  <div data-testid="business-bcc-visible">
                    BCC (Visible):{" "}
                    {emailDraft.bcc.map((r) => r.email_address).join(", ")}
                  </div>
                )}
                <pre className="whitespace-pre-wrap pt-1 font-sans text-sm text-zinc-100">
                  {emailDraft.plain_text_body}
                </pre>
              </div>
            ) : (
              <p className="text-zinc-400">No email draft selected.</p>
            )}
          </div>
        )}

        {activeTab === "Action Items" && (
          <div className="flex flex-col gap-2 text-xs">
            {actionItems.length === 0 ? (
              <p className="text-zinc-400">No action items.</p>
            ) : (
              actionItems.map((item) => (
                <div
                  key={item.action_item_id}
                  className="flex items-center justify-between rounded border border-zinc-700 bg-zinc-950 p-2"
                >
                  <div>
                    <div className="font-semibold">{item.title}</div>
                    <div className="text-zinc-400">Status: {item.status}</div>
                  </div>
                  {item.status === "proposed" && onConfirmActionItem && (
                    <button
                      type="button"
                      onClick={() => onConfirmActionItem(item.action_item_id)}
                      className="rounded bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-950"
                    >
                      Confirm
                    </button>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Business Documents" && (
          <div className="flex flex-col gap-2 text-xs">
            {document ? (
              <div className="rounded border border-zinc-700 bg-zinc-950 p-2">
                <div className="font-semibold">
                  {document.title} ({document.document_type})
                </div>
                {document.review_warning && (
                  <p className="mt-1 rounded border border-amber-700/60 bg-amber-950/30 p-1.5 text-amber-200">
                    {document.review_warning}
                  </p>
                )}
                <pre className="mt-2 whitespace-pre-wrap font-sans text-sm text-zinc-100">
                  {document.content}
                </pre>
              </div>
            ) : (
              <p className="text-zinc-400">No business document selected.</p>
            )}
          </div>
        )}

        {!["Email Drafts", "Action Items", "Business Documents"].includes(activeTab) && (
          <p className="text-xs text-zinc-400">
            {activeTab} view ready (local-only, no mailbox or send controls).
          </p>
        )}
      </div>
    </section>
  );
};
