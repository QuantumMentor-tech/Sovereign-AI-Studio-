import React, { useState } from "react";
import type {
  ResearchClaimRecord,
  ResearchEvidenceRecord,
} from "../../shared/research-evidence-contracts.js";
import type { ResearchProjectRecord } from "../../shared/research-project-contracts.js";
import type { ResearchSourceRecord } from "../../shared/research-source-contracts.js";

export type ResearchTab =
  | "Research Question"
  | "Scope"
  | "Plan"
  | "Queries"
  | "Sources"
  | "Source Review"
  | "Evidence"
  | "Claims"
  | "Contradictions"
  | "Gaps"
  | "Comparisons"
  | "Timeline"
  | "Report"
  | "Citations"
  | "Export"
  | "Settings";

const TABS: ResearchTab[] = [
  "Research Question",
  "Scope",
  "Plan",
  "Queries",
  "Sources",
  "Source Review",
  "Evidence",
  "Claims",
  "Contradictions",
  "Gaps",
  "Comparisons",
  "Timeline",
  "Report",
  "Citations",
  "Export",
  "Settings",
];

export interface ResearchWorkspacePanelProps {
  enabled: boolean;
  project?: ResearchProjectRecord | null;
  sources?: ResearchSourceRecord[];
  evidence?: ResearchEvidenceRecord[];
  claims?: ResearchClaimRecord[];
  onToggleEnabled?: (nextEnabled: boolean) => void;
  onAcceptSource?: (sourceId: string) => Promise<void>;
  onRejectSource?: (sourceId: string) => Promise<void>;
}

export const ResearchWorkspacePanel: React.FC<ResearchWorkspacePanelProps> = ({
  enabled,
  project = null,
  sources = [],
  evidence = [],
  claims = [],
  onToggleEnabled,
  onAcceptSource,
  onRejectSource,
}) => {
  const [activeTab, setActiveTab] = useState<ResearchTab>("Research Question");

  return (
    <section
      aria-label="Sovereign Research Workspace"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">Sovereign Research Agent</h2>
          <p className="text-xs text-zinc-400">
            Evidence-first, citation-validated, local-first research workspace
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="research-agent-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Research Agent" : "Enable Research Agent"}
            </button>
          )}
        </div>
      </header>

      <nav aria-label="Research Workspace Sections" className="flex flex-wrap gap-1.5">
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
        {activeTab === "Research Question" && (
          <div className="text-xs">
            {project ? (
              <div>
                <div className="font-semibold">{project.title}</div>
                <div className="text-zinc-400">
                  Type: {project.research_type} · Risk: {project.risk_level} · Status:{" "}
                  {project.status}
                </div>
              </div>
            ) : (
              <p className="text-zinc-400">No research project selected.</p>
            )}
          </div>
        )}

        {(activeTab === "Sources" || activeTab === "Source Review") && (
          <div className="flex flex-col gap-2 text-xs">
            {sources.length === 0 ? (
              <p className="text-zinc-400">No sources discovered yet.</p>
            ) : (
              sources.map((s) => (
                <div
                  key={s.research_source_id}
                  className="flex flex-col gap-1.5 rounded border border-zinc-700 bg-zinc-950 p-2"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold">{s.title}</span>
                    <span className="text-zinc-400">
                      {s.source_category} · {s.freshness_state} · {s.status}
                    </span>
                  </div>
                  <div className="text-zinc-300">
                    Authority: {s.quality_dimensions.authority ?? "unknown"} · Evidence:{" "}
                    {s.quality_dimensions.evidence_quality ?? "unknown"}
                  </div>
                  {s.status === "validated" && (
                    <div className="flex gap-2">
                      {onAcceptSource && (
                        <button
                          type="button"
                          onClick={() => onAcceptSource(s.research_source_id)}
                          className="rounded bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-950"
                        >
                          Accept Source
                        </button>
                      )}
                      {onRejectSource && (
                        <button
                          type="button"
                          onClick={() => onRejectSource(s.research_source_id)}
                          className="rounded border border-zinc-700 px-2.5 py-1 text-xs text-zinc-200"
                        >
                          Reject Source
                        </button>
                      )}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Evidence" && (
          <div className="flex flex-col gap-2 text-xs">
            {evidence.length === 0 ? (
              <p className="text-zinc-400">No evidence extracted yet.</p>
            ) : (
              evidence.map((ev) => (
                <div
                  key={ev.research_evidence_id}
                  className="rounded border border-zinc-700 bg-zinc-950 p-2"
                >
                  <div className="text-zinc-400">
                    {ev.evidence_type} · Strength: {ev.strength} · Injection:{" "}
                    {ev.injection_state}
                  </div>
                  <p className="mt-1 text-zinc-100">{ev.evidence_text}</p>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Claims" && (
          <div className="flex flex-col gap-2 text-xs">
            {claims.length === 0 ? (
              <p className="text-zinc-400">No claims evaluated yet.</p>
            ) : (
              claims.map((c) => (
                <div
                  key={c.research_claim_id}
                  className="rounded border border-zinc-700 bg-zinc-950 p-2"
                >
                  <div className="font-semibold">{c.claim_text}</div>
                  <div className="text-zinc-400">
                    Support: {c.support_state} · Confidence: {c.confidence}
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {!["Research Question", "Sources", "Source Review", "Evidence", "Claims"].includes(
          activeTab
        ) && (
          <p className="text-xs text-zinc-400">
            {activeTab} view ready (evidence-first, no unrestricted browser bar).
          </p>
        )}
      </div>
    </section>
  );
};
