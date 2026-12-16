import React, { useState } from "react";
import type { CodingTaskRecord } from "../../shared/coding-agent-contracts.js";
import type { CodingChangeItem } from "../../shared/coding-change-contracts.js";
import type { CodingPlanRecord } from "../../shared/coding-plan-contracts.js";
import type { CodingCompletionReport } from "../../shared/coding-review-contracts.js";
import type { CodingTestRunRecord } from "../../shared/coding-test-contracts.js";

export type CodingTab =
  | "Task"
  | "Repository"
  | "Instructions"
  | "Architecture"
  | "Plan"
  | "Changes"
  | "Diffs"
  | "Tests"
  | "Git"
  | "Review"
  | "Completion Report"
  | "Settings";

const TABS: CodingTab[] = [
  "Task",
  "Repository",
  "Instructions",
  "Architecture",
  "Plan",
  "Changes",
  "Diffs",
  "Tests",
  "Git",
  "Review",
  "Completion Report",
  "Settings",
];

export interface CodingAgentPanelProps {
  enabled: boolean;
  task?: CodingTaskRecord | null;
  plan?: CodingPlanRecord | null;
  changes?: CodingChangeItem[];
  tests?: CodingTestRunRecord[];
  completionReport?: CodingCompletionReport | null;
  onToggleEnabled?: (nextEnabled: boolean) => void;
  onApprovePlan?: (taskId: string) => Promise<void>;
  onRejectPlan?: (taskId: string) => Promise<void>;
  onApproveChange?: (taskId: string, changeId: string) => Promise<void>;
  onRejectChange?: (taskId: string, changeId: string) => Promise<void>;
}

export const CodingAgentPanel: React.FC<CodingAgentPanelProps> = ({
  enabled,
  task = null,
  plan = null,
  changes = [],
  tests = [],
  completionReport = null,
  onToggleEnabled,
  onApprovePlan,
  onRejectPlan,
  onApproveChange,
  onRejectChange,
}) => {
  const [activeTab, setActiveTab] = useState<CodingTab>("Task");

  return (
    <section
      aria-label="Sovereign Coding Agent"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">Sovereign Coding Agent</h2>
          <p className="text-xs text-zinc-400">
            Repository-confined, plan-first, diff-based coding specialist
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="coding-agent-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Coding Agent" : "Enable Coding Agent"}
            </button>
          )}
        </div>
      </header>

      <nav aria-label="Coding Agent Sections" className="flex flex-wrap gap-1.5">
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
        {activeTab === "Task" && (
          <div className="flex flex-col gap-1">
            <div className="text-xs text-zinc-400">
              State: {task ? task.state : "No active task"}
            </div>
            <p>{task ? task.objective : "Select or create a repository-bound coding task."}</p>
          </div>
        )}

        {activeTab === "Plan" && plan && (
          <div className="flex flex-col gap-3">
            <div className="text-xs text-zinc-400">
              Plan {plan.plan_id} (rev {plan.current_revision}) · Status: {plan.status}
            </div>
            <p className="text-sm">{plan.revision.objective}</p>
            <div className="text-xs text-zinc-300">
              Rollback: {plan.revision.rollback_plan}
            </div>
            {plan.status === "awaiting-plan-approval" && task && (
              <div className="flex gap-2">
                {onApprovePlan && (
                  <button
                    type="button"
                    onClick={() => onApprovePlan(task.task_id)}
                    className="rounded bg-zinc-100 px-3 py-1 text-xs font-semibold text-zinc-950"
                  >
                    Approve Plan
                  </button>
                )}
                {onRejectPlan && (
                  <button
                    type="button"
                    onClick={() => onRejectPlan(task.task_id)}
                    className="rounded border border-zinc-700 px-3 py-1 text-xs text-zinc-200"
                  >
                    Reject Plan
                  </button>
                )}
              </div>
            )}
          </div>
        )}

        {(activeTab === "Changes" || activeTab === "Diffs") && (
          <div className="flex flex-col gap-2">
            {changes.length === 0 ? (
              <p className="text-xs text-zinc-400">No file change proposals.</p>
            ) : (
              changes.map((c) => (
                <div
                  key={c.change_id}
                  className="flex flex-col gap-2 rounded border border-zinc-700 bg-zinc-950 p-2 text-xs"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono">{c.relative_path}</span>
                    <span>
                      {c.operation} · {c.status}
                    </span>
                  </div>
                  <pre className="overflow-x-auto rounded bg-zinc-900 p-2 font-mono text-xs text-zinc-200">
                    {c.diff_text}
                  </pre>
                  {c.status === "pending_approval" && task && (
                    <div className="flex gap-2">
                      {onApproveChange && (
                        <button
                          type="button"
                          onClick={() => onApproveChange(task.task_id, c.change_id)}
                          className="rounded bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-950"
                        >
                          Approve Change
                        </button>
                      )}
                      {onRejectChange && (
                        <button
                          type="button"
                          onClick={() => onRejectChange(task.task_id, c.change_id)}
                          className="rounded border border-zinc-700 px-2.5 py-1 text-xs text-zinc-200"
                        >
                          Reject Change
                        </button>
                      )}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Tests" && (
          <div className="flex flex-col gap-2 text-xs">
            {tests.length === 0 ? (
              <p className="text-zinc-400">No sandboxed test runs yet.</p>
            ) : (
              tests.map((t) => (
                <div key={t.test_run_id} className="rounded border border-zinc-700 p-2">
                  <div>
                    {t.command_profile} ({t.sandbox_backend}) · {t.state}
                  </div>
                  <div className="text-zinc-400">{t.summary}</div>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Completion Report" && (
          <div className="text-xs">
            {completionReport ? (
              <div className="flex flex-col gap-1">
                <div>State: {completionReport.state}</div>
                <p>{completionReport.summary}</p>
                <div className="text-zinc-400">
                  Rollback: {completionReport.rollback_note}
                </div>
              </div>
            ) : (
              <p className="text-zinc-400">Completion report not generated yet.</p>
            )}
          </div>
        )}

        {!["Task", "Plan", "Changes", "Diffs", "Tests", "Completion Report"].includes(
          activeTab
        ) && (
          <p className="text-xs text-zinc-400">
            {activeTab} view ready (repository-confined, no raw shell).
          </p>
        )}
      </div>
    </section>
  );
};
