import React, { useState } from "react";
import type { MarketingAnalyticsSummary } from "../../shared/marketing-analytics-contracts.js";
import type { MarketingCampaignBrief } from "../../shared/marketing-campaign-contracts.js";
import type { SeoAuditRecord } from "../../shared/seo-audit-contracts.js";

export type MarketingTab =
  | "Brand"
  | "Audience"
  | "Goals"
  | "SEO Audits"
  | "Keywords"
  | "Topic Clusters"
  | "Content Gaps"
  | "Content Briefs"
  | "Metadata"
  | "Internal Links"
  | "Campaigns"
  | "Content Calendar"
  | "Copy Drafts"
  | "Funnels"
  | "Analytics"
  | "Experiments"
  | "Reviews"
  | "Exports"
  | "Settings";

const TABS: MarketingTab[] = [
  "Brand",
  "Audience",
  "Goals",
  "SEO Audits",
  "Keywords",
  "Topic Clusters",
  "Content Gaps",
  "Content Briefs",
  "Metadata",
  "Internal Links",
  "Campaigns",
  "Content Calendar",
  "Copy Drafts",
  "Funnels",
  "Analytics",
  "Experiments",
  "Reviews",
  "Exports",
  "Settings",
];

export interface MarketingWorkspacePanelProps {
  enabled: boolean;
  seoAudit?: SeoAuditRecord | null;
  campaign?: MarketingCampaignBrief | null;
  analyticsSummary?: MarketingAnalyticsSummary | null;
  onToggleEnabled?: (nextEnabled: boolean) => void;
}

export const MarketingWorkspacePanel: React.FC<MarketingWorkspacePanelProps> = ({
  enabled,
  seoAudit = null,
  campaign = null,
  analyticsSummary = null,
  onToggleEnabled,
}) => {
  const [activeTab, setActiveTab] = useState<MarketingTab>("SEO Audits");

  return (
    <section
      aria-label="Sovereign Marketing Workspace"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">
            Sovereign SEO and Digital Marketing Agent
          </h2>
          <p className="text-xs text-zinc-400">
            Ethical, evidence-aware SEO &amp; campaign planning · No publishing or spend
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="marketing-agent-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Marketing Agent" : "Enable Marketing Agent"}
            </button>
          )}
        </div>
      </header>

      <nav aria-label="Marketing Workspace Sections" className="flex flex-wrap gap-1.5">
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
        {activeTab === "SEO Audits" && (
          <div className="flex flex-col gap-2 text-xs">
            {seoAudit ? (
              <>
                <div className="font-semibold">
                  Source: {seoAudit.audited_source} ({seoAudit.audit_scope})
                </div>
                <div className="text-zinc-400">
                  Pages reviewed: {seoAudit.pages_reviewed} · {seoAudit.crawl_limitations}
                </div>
                {(seoAudit.findings ?? []).map((f) => (
                  <div
                    key={f.finding_id}
                    className="rounded border border-zinc-700 bg-zinc-950 p-2"
                  >
                    <span className="font-semibold">
                      [{f.severity}] {f.category}:
                    </span>{" "}
                    {f.description}
                  </div>
                ))}
              </>
            ) : (
              <p className="text-zinc-400">No SEO audit selected.</p>
            )}
          </div>
        )}

        {activeTab === "Campaigns" && (
          <div className="flex flex-col gap-2 text-xs">
            <p className="rounded border border-zinc-700 bg-zinc-950 p-2 text-zinc-300">
              Sovereign AI Studio prepares campaign plans and drafts only. It does not
              launch campaigns, purchase ads, publish posts, or send messages.
            </p>
            {campaign ? (
              <div className="rounded border border-zinc-700 bg-zinc-950 p-2">
                <div className="font-semibold">{campaign.campaign_name}</div>
                <div className="text-zinc-400">
                  Budget: {campaign.budget_placeholder} · Consent:{" "}
                  {campaign.consent_requirements}
                </div>
              </div>
            ) : (
              <p className="text-zinc-400">No campaign brief selected.</p>
            )}
          </div>
        )}

        {activeTab === "Analytics" && (
          <div className="flex flex-col gap-2 text-xs">
            {analyticsSummary ? (
              <div className="rounded border border-zinc-700 bg-zinc-950 p-2">
                <div className="font-semibold">
                  File: {analyticsSummary.source_file} ({analyticsSummary.data_period})
                </div>
                <div className="text-zinc-400">
                  Live account connected: {analyticsSummary.live_account_connected ? "Yes" : "No"}
                </div>
              </div>
            ) : (
              <p className="text-zinc-400">
                No user-selected data file summarized yet (live account connections disabled).
              </p>
            )}
          </div>
        )}

        {!["SEO Audits", "Campaigns", "Analytics"].includes(activeTab) && (
          <p className="text-xs text-zinc-400">
            {activeTab} view ready (recommendation &amp; draft only, no publish or spend).
          </p>
        )}
      </div>
    </section>
  );
};
