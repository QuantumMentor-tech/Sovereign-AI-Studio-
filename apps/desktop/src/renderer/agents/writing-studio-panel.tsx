import React, { useState } from "react";
import type { DraftRecord } from "../../shared/writing-draft-contracts.js";
import type { OutlineRecord } from "../../shared/writing-outline-contracts.js";
import type { WritingProjectRecord } from "../../shared/writing-project-contracts.js";
import type { WritingEditorialReview } from "../../shared/writing-review-contracts.js";

export type WritingTab =
  | "Writing Projects"
  | "Outline"
  | "Draft"
  | "Sources"
  | "Citations"
  | "Editorial Review"
  | "Style Guide"
  | "Terminology"
  | "Revisions"
  | "Export"
  | "Settings";

const TABS: WritingTab[] = [
  "Writing Projects",
  "Outline",
  "Draft",
  "Sources",
  "Citations",
  "Editorial Review",
  "Style Guide",
  "Terminology",
  "Revisions",
  "Export",
  "Settings",
];

export interface WritingStudioPanelProps {
  enabled: boolean;
  project?: WritingProjectRecord | null;
  outline?: OutlineRecord | null;
  draft?: DraftRecord | null;
  review?: WritingEditorialReview | null;
  onToggleEnabled?: (nextEnabled: boolean) => void;
  onApproveOutline?: (projectId: string) => Promise<void>;
  onExportDraft?: (draftId: string) => Promise<void>;
}

export const WritingStudioPanel: React.FC<WritingStudioPanelProps> = ({
  enabled,
  project = null,
  outline = null,
  draft = null,
  review = null,
  onToggleEnabled,
  onApproveOutline,
  onExportDraft,
}) => {
  const [activeTab, setActiveTab] = useState<WritingTab>("Writing Projects");

  return (
    <section
      aria-label="Sovereign Writing Studio"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">
            Sovereign Writing and Publishing Agent
          </h2>
          <p className="text-xs text-zinc-400">
            Source-aware, citation-aware, local-first writing studio
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="writing-agent-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Writing Agent" : "Enable Writing Agent"}
            </button>
          )}
        </div>
      </header>

      <nav aria-label="Writing Studio Sections" className="flex flex-wrap gap-1.5">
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
        {activeTab === "Writing Projects" && (
          <div className="text-xs">
            {project ? (
              <div>
                <div className="font-semibold">{project.title}</div>
                <div className="text-zinc-400">
                  {project.content_type} · {project.purpose} · {project.status}
                </div>
              </div>
            ) : (
              <p className="text-zinc-400">No writing project selected.</p>
            )}
          </div>
        )}

        {activeTab === "Outline" && outline && (
          <div className="flex flex-col gap-2 text-xs">
            <div className="font-semibold">
              {outline.title} ({outline.status})
            </div>
            <p className="text-zinc-300">{outline.thesis_or_objective}</p>
            {outline.status !== "approved" && project && onApproveOutline && (
              <div>
                <button
                  type="button"
                  onClick={() => onApproveOutline(project.writing_project_id)}
                  className="rounded bg-zinc-100 px-3 py-1 text-xs font-semibold text-zinc-950"
                >
                  Approve Outline
                </button>
              </div>
            )}
          </div>
        )}

        {activeTab === "Draft" && (
          <div className="flex flex-col gap-2 text-xs">
            {draft ? (
              <>
                <div className="text-zinc-400">
                  Revision {draft.current_revision} · Originality:{" "}
                  {draft.originality_state}
                </div>
                <pre className="whitespace-pre-wrap rounded bg-zinc-950 p-2 font-sans text-sm text-zinc-100">
                  {draft.content}
                </pre>
              </>
            ) : (
              <p className="text-zinc-400">No draft created yet.</p>
            )}
          </div>
        )}

        {activeTab === "Editorial Review" && (
          <div className="flex flex-col gap-2 text-xs">
            {review ? (
              <>
                <div>Readiness: {review.readiness_status}</div>
                {review.issues.map((iss) => (
                  <div
                    key={iss.issue_id}
                    className="rounded border border-zinc-700 bg-zinc-950 p-2"
                  >
                    <span className="font-semibold">
                      [{iss.severity}] {iss.category}:
                    </span>{" "}
                    {iss.description}
                  </div>
                ))}
              </>
            ) : (
              <p className="text-zinc-400">No editorial review run yet.</p>
            )}
          </div>
        )}

        {activeTab === "Export" && (
          <div className="flex flex-col gap-2 text-xs">
            <p className="rounded border border-zinc-700 bg-zinc-950 p-2 text-zinc-300">
              This step prepares local publication-ready files. It does not publish,
              post, upload, or send them.
            </p>
            {draft && onExportDraft && (
              <div>
                <button
                  type="button"
                  onClick={() => onExportDraft(draft.draft_id)}
                  className="rounded bg-zinc-100 px-3 py-1 text-xs font-semibold text-zinc-950"
                >
                  Propose Local Export
                </button>
              </div>
            )}
          </div>
        )}

        {!["Writing Projects", "Outline", "Draft", "Editorial Review", "Export"].includes(
          activeTab
        ) && (
          <p className="text-xs text-zinc-400">
            {activeTab} panel ready (local-only, no publishing or sending).
          </p>
        )}
      </div>
    </section>
  );
};
