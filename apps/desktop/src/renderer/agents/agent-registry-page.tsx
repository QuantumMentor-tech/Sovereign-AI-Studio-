/**
 * Agent Registry & Skill Manifest Page (Phase 8 Step 46).
 * Declarative registry only — no Run Agent or skill execution controls exist.
 */
import React, { useCallback, useEffect, useState } from 'react';
import { Button, Card, Stack } from '@sovereign/design-system';
import type {
  AgentDefinitionRecord,
  AgentSkillAssignmentRecord,
  CompatibilityEvaluationRecord,
} from '../../shared/agent-registry-contracts.js';
import type { SkillDefinitionRecord } from '../../shared/skill-manifest-contracts.js';

export function AgentRegistryPage(): React.JSX.Element {
  const [agents, setAgents] = useState<AgentDefinitionRecord[]>([]);
  const [skills, setSkills] = useState<SkillDefinitionRecord[]>([]);
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);
  const [assignments, setAssignments] = useState<AgentSkillAssignmentRecord[]>([]);
  const [compatibility, setCompatibility] = useState<CompatibilityEvaluationRecord | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    const agentApi = window.sovereign?.agents;
    const skillApi = window.sovereign?.skills;
    if (!agentApi || !skillApi) return;
    const [aRes, sRes] = await Promise.all([agentApi.list(), skillApi.list()]);
    if (aRes.ok && aRes.data) {
      setAgents(aRes.data.items);
      if (!selectedAgentId && aRes.data.items[0]) {
        setSelectedAgentId(aRes.data.items[0].agent_id);
      }
    }
    if (sRes.ok && sRes.data) {
      setSkills(sRes.data.items);
    }
  }, [selectedAgentId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  useEffect(() => {
    const agentApi = window.sovereign?.agents;
    if (!agentApi || !selectedAgentId) return;
    void (async () => {
      const [skRes, compRes] = await Promise.all([
        agentApi.listSkills(selectedAgentId),
        agentApi.getCompatibility(selectedAgentId),
      ]);
      if (skRes.ok && skRes.data) setAssignments(skRes.data.items);
      if (compRes.ok && compRes.data) setCompatibility(compRes.data.compatibility);
    })();
  }, [selectedAgentId]);

  const selectedAgent = agents.find((a) => a.agent_id === selectedAgentId) ?? null;

  const handleToggleEnable = async (agent: AgentDefinitionRecord) => {
    const agentApi = window.sovereign?.agents;
    if (!agentApi) return;
    const res = agent.enabled
      ? await agentApi.disable(agent.agent_id)
      : await agentApi.enable(agent.agent_id, agent.risk_level === 'high');
    if (res.ok) {
      setStatusMessage(
        `${agent.display_name} ${agent.enabled ? 'disabled' : 'enabled'}.`
      );
      void loadAll();
    } else if (res.error) {
      setStatusMessage(res.error);
    }
  };

  return (
    <Stack gap={4}>
      <Card variant="outlined">
        <Card.Header>
          <div>
            <h2 style={{ margin: 0 }}>Agent Registry</h2>
            <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
              Built-in declarative agent definitions and skill manifests. All agents default to disabled; execution is not enabled in Step 46.
            </p>
          </div>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            {statusMessage && <div role="status">{statusMessage}</div>}
            <table aria-label="Agent Definitions Table" style={{ width: '100%', borderCollapse: 'collapse', fontSize: 'var(--sov-font-size-200)' }}>
              <thead>
                <tr>
                  <th style={{ textAlign: 'left', padding: 6 }}>Agent</th>
                  <th style={{ textAlign: 'left', padding: 6 }}>Category</th>
                  <th style={{ textAlign: 'left', padding: 6 }}>Risk</th>
                  <th style={{ textAlign: 'left', padding: 6 }}>Review Policy</th>
                  <th style={{ textAlign: 'left', padding: 6 }}>Status</th>
                  <th style={{ textAlign: 'left', padding: 6 }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {agents.map((a) => (
                  <tr key={a.agent_id} style={{ borderTop: '1px solid var(--sov-color-border-subtle, #333)' }}>
                    <td style={{ padding: 6 }}>
                      <Button variant="ghost" size="sm" onClick={() => setSelectedAgentId(a.agent_id)}>
                        {a.display_name}
                      </Button>
                    </td>
                    <td style={{ padding: 6 }}>{a.agent_category}</td>
                    <td style={{ padding: 6 }}>Risk: {a.risk_level}</td>
                    <td style={{ padding: 6 }}>{a.human_review_policy}</td>
                    <td style={{ padding: 6 }}>{a.enabled ? 'Enabled' : 'Disabled'}</td>
                    <td style={{ padding: 6 }}>
                      <Button variant="secondary" size="sm" onClick={() => { void handleToggleEnable(a); }}>
                        {a.enabled ? 'Disable' : 'Enable'}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Stack>
        </Card.Body>
      </Card>

      {selectedAgent && (
        <Card variant="outlined">
          <Card.Header>
            <h3 style={{ margin: 0 }}>{selectedAgent.display_name} (v{selectedAgent.current_version})</h3>
          </Card.Header>
          <Card.Body>
            <Stack gap={2}>
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>{selectedAgent.description}</div>
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                <strong>Permissions:</strong>{' '}
                {Array.isArray(selectedAgent.manifest['permission_profile'])
                  ? (selectedAgent.manifest['permission_profile'] as string[]).join(', ')
                  : 'none'}
              </div>
              {compatibility && (
                <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                  <strong>Compatibility:</strong> {compatibility.result}
                  {compatibility.warnings.length > 0 ? ` — ${compatibility.warnings.join('; ')}` : ''}
                </div>
              )}
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                <strong>Assigned Skills ({assignments.length}):</strong>
                <ul style={{ margin: '4px 0', paddingLeft: 18 }}>
                  {assignments.map((asgn) => (
                    <li key={asgn.assignment_id}>
                      {asgn.skill_id} ({asgn.assignment_type}) — v{asgn.skill_version}
                    </li>
                  ))}
                </ul>
              </div>
            </Stack>
          </Card.Body>
        </Card>
      )}

      <Card variant="outlined">
        <Card.Header>
          <h3 style={{ margin: 0 }}>Skill Manifests ({skills.length})</h3>
        </Card.Header>
        <Card.Body>
          <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
            {skills.map((s) => (
              <div key={s.skill_id} style={{ padding: '4px 0', borderTop: '1px solid var(--sov-color-border-subtle, #333)' }}>
                <strong>{s.display_name}</strong> ({s.skill_id}) | {s.skill_category} | {s.status} | Risk: {s.risk_level}
              </div>
            ))}
          </div>
        </Card.Body>
      </Card>
    </Stack>
  );
}
