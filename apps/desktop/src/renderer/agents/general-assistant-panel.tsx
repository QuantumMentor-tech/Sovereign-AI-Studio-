import React, { useState } from "react";
import type { GeneralAssistantTaskMode } from "../../shared/general-assistant-contracts.js";
import type { GeneralAssistantResponse } from "../../shared/general-assistant-response-contracts.js";
import type { GeneralAssistantToolProposal } from "../../shared/general-assistant-action-contracts.js";

export interface GeneralAssistantPanelProps {
  sessionId: string;
  projectId?: string | null;
  enabled: boolean;
  onToggleEnabled?: (nextEnabled: boolean) => void;
  onSendPrompt?: (prompt: string) => Promise<GeneralAssistantResponse | null>;
  onApproveProposal?: (proposalId: string) => Promise<void>;
  onRejectProposal?: (proposalId: string) => Promise<void>;
  initialResponse?: GeneralAssistantResponse | null;
}

const MODE_LABELS: Record<GeneralAssistantTaskMode, string> = {
  conversation: "Conversation",
  clarification: "Clarification Needed",
  "direct-answer": "Direct Answer",
  "memory-assisted": "Memory-Assisted",
  "project-assisted": "Project-Assisted",
  "rag-assisted": "RAG-Grounded",
  planning: "Planning",
  "tool-proposal": "Tool Proposal",
  "approved-tool-execution": "Approved Tool Execution",
  "specialist-recommendation": "Specialist Recommendation",
  unsupported: "Unsupported",
  "policy-blocked": "Policy Blocked",
};

export const GeneralAssistantPanel: React.FC<GeneralAssistantPanelProps> = ({
  sessionId,
  projectId,
  enabled,
  onToggleEnabled,
  onSendPrompt,
  onApproveProposal,
  onRejectProposal,
  initialResponse = null,
}) => {
  const [prompt, setPrompt] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [response, setResponse] = useState<GeneralAssistantResponse | null>(
    initialResponse
  );

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim() || !onSendPrompt || !enabled) return;
    setSubmitting(true);
    try {
      const res = await onSendPrompt(prompt.trim());
      if (res) {
        setResponse(res);
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section
      aria-label="Sovereign General Assistant"
      className="flex flex-col gap-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4 text-zinc-100"
    >
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-3">
        <div>
          <h2 className="text-base font-semibold">Sovereign General Assistant</h2>
          <p className="text-xs text-zinc-400">
            Local-first general assistant · Session: {sessionId}
            {projectId ? ` · Project: ${projectId}` : ""}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="rounded border border-zinc-700 px-2 py-0.5 text-xs"
            data-testid="general-assistant-status-badge"
          >
            {enabled ? "Enabled" : "Disabled by default"}
          </span>
          {onToggleEnabled && (
            <button
              type="button"
              onClick={() => onToggleEnabled(!enabled)}
              className="rounded border border-zinc-700 bg-zinc-900 px-3 py-1 text-xs font-medium hover:bg-zinc-800 focus:outline-none focus:ring-2 focus:ring-zinc-400"
            >
              {enabled ? "Disable Assistant" : "Enable Assistant"}
            </button>
          )}
        </div>
      </header>

      <form onSubmit={handleSubmit} className="flex flex-col gap-2">
        <label htmlFor="ga-prompt-input" className="text-xs font-medium text-zinc-300">
          Ask Sovereign General Assistant
        </label>
        <textarea
          id="ga-prompt-input"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={!enabled || submitting}
          rows={3}
          placeholder={
            enabled
              ? "Ask a question, request a plan, or ask to inspect an approved workspace..."
              : "Enable Sovereign General Assistant above to begin."
          }
          className="w-full rounded border border-zinc-700 bg-zinc-900 p-2 text-sm text-zinc-100 focus:outline-none focus:ring-2 focus:ring-zinc-400 disabled:opacity-50"
        />
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={!enabled || submitting || !prompt.trim()}
            className="rounded bg-zinc-100 px-4 py-1.5 text-xs font-semibold text-zinc-950 hover:bg-zinc-200 focus:outline-none focus:ring-2 focus:ring-zinc-400 disabled:opacity-50"
          >
            {submitting ? "Processing..." : "Send"}
          </button>
        </div>
      </form>

      {response && (
        <div
          className="flex flex-col gap-3 rounded border border-zinc-800 bg-zinc-900/70 p-3"
          data-testid="general-assistant-response"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-zinc-400">
            <span data-testid="general-assistant-mode-label">
              Mode: {MODE_LABELS[response.task_mode] ?? response.task_mode}
            </span>
            <span>Target: {response.execution_target}</span>
          </div>

          <p className="whitespace-pre-wrap text-sm text-zinc-100">
            {response.answer_text}
          </p>

          {response.uncertainty_note && (
            <p className="rounded border border-amber-700/60 bg-amber-950/30 p-2 text-xs text-amber-200">
              {response.uncertainty_note}
            </p>
          )}

          {response.specialist_recommendation && (
            <div className="rounded border border-zinc-700 bg-zinc-950 p-2 text-xs">
              <strong>
                Recommended Specialist:{" "}
                {response.specialist_recommendation.display_name}
              </strong>{" "}
              ({response.specialist_recommendation.available ? "Available" : "Unavailable — " + response.specialist_recommendation.planned_step})
              <p className="mt-1 text-zinc-300">
                {response.specialist_recommendation.reason}
              </p>
            </div>
          )}

          {response.tool_proposals.length > 0 && (
            <div className="flex flex-col gap-2">
              <h3 className="text-xs font-semibold text-zinc-300">
                Tool Proposals (Human Approval Required)
              </h3>
              {response.tool_proposals.map((prop: GeneralAssistantToolProposal) => (
                <div
                  key={prop.proposal_id}
                  className="flex flex-col gap-2 rounded border border-zinc-700 bg-zinc-950 p-2 text-xs"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-medium">{prop.tool_id}</span>
                    <span className="text-zinc-400">Status: {prop.status}</span>
                  </div>
                  <p className="text-zinc-300">{prop.preview_summary}</p>
                  {prop.status === "pending_approval" && (
                    <div className="flex gap-2">
                      {onApproveProposal && (
                        <button
                          type="button"
                          onClick={() => onApproveProposal(prop.proposal_id)}
                          className="rounded bg-zinc-100 px-2.5 py-1 text-xs font-semibold text-zinc-950 hover:bg-zinc-200"
                        >
                          Approve
                        </button>
                      )}
                      {onRejectProposal && (
                        <button
                          type="button"
                          onClick={() => onRejectProposal(prop.proposal_id)}
                          className="rounded border border-zinc-700 px-2.5 py-1 text-xs text-zinc-200 hover:bg-zinc-800"
                        >
                          Reject
                        </button>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
};
