/**
 * Electron-main HTTP client for Phase 8 Step 46 Agent & Skill Registry APIs.
 */
import type {
  AgentDefinitionRecord,
  AgentSkillAssignmentRecord,
  AgentVersionRecord,
  AssignmentType,
  CompatibilityEvaluationRecord,
} from '../../shared/agent-registry-contracts.js';
import type {
  SkillDefinitionRecord,
  SkillVersionRecord,
} from '../../shared/skill-manifest-contracts.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface AgentRegistryBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendAgentRegistryClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<AgentRegistryBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: 'Backend is not ready.' };
    try {
      const res = await fetch(`http://127.0.0.1:${cfg.port}${path}`, {
        ...init,
        headers: {
          Authorization: `Bearer ${cfg.token}`,
          ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
          ...(init?.headers ?? {}),
        },
      });
      if (!res.ok) {
        const text = await res.text().catch(() => '');
        return { ok: false, error: text || `Request failed (${res.status})` };
      }
      return { ok: true, data: (await res.json()) as T };
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Agent registry request failed.',
      };
    }
  }

  listAgents() {
    return this.requestJson<{ items: AgentDefinitionRecord[] }>('/api/v1/agents');
  }

  getAgent(agentId: string) {
    return this.requestJson<{ agent: AgentDefinitionRecord }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}`
    );
  }

  listAgentVersions(agentId: string) {
    return this.requestJson<{ items: AgentVersionRecord[] }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/versions`
    );
  }

  getAgentCompatibility(agentId: string) {
    return this.requestJson<{ compatibility: CompatibilityEvaluationRecord }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/compatibility`
    );
  }

  enableAgent(agentId: string, confirmHighRisk = false) {
    return this.requestJson<{ agent: AgentDefinitionRecord }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/enable`,
      {
        method: 'POST',
        body: JSON.stringify({ confirm_high_risk: confirmHighRisk }),
      }
    );
  }

  disableAgent(agentId: string) {
    return this.requestJson<{ agent: AgentDefinitionRecord }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/disable`,
      { method: 'POST' }
    );
  }

  listAgentSkills(agentId: string) {
    return this.requestJson<{ items: AgentSkillAssignmentRecord[] }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/skills`
    );
  }

  assignSkill(agentId: string, skillId: string, assignmentType: AssignmentType = 'optional') {
    return this.requestJson<{ assignment: AgentSkillAssignmentRecord }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/skills/${encodeURIComponent(skillId)}/assign`,
      {
        method: 'POST',
        body: JSON.stringify({ assignment_type: assignmentType }),
      }
    );
  }

  unassignSkill(agentId: string, skillId: string) {
    return this.requestJson<{ removed: boolean; agent_id: string; skill_id: string }>(
      `/api/v1/agents/${encodeURIComponent(agentId)}/skills/${encodeURIComponent(skillId)}/unassign`,
      { method: 'POST' }
    );
  }

  listSkills() {
    return this.requestJson<{ items: SkillDefinitionRecord[] }>('/api/v1/skills');
  }

  getSkill(skillId: string) {
    return this.requestJson<{ skill: SkillDefinitionRecord }>(
      `/api/v1/skills/${encodeURIComponent(skillId)}`
    );
  }

  listSkillVersions(skillId: string) {
    return this.requestJson<{ items: SkillVersionRecord[] }>(
      `/api/v1/skills/${encodeURIComponent(skillId)}/versions`
    );
  }

  getSkillCompatibility(skillId: string) {
    return this.requestJson<{ compatibility: CompatibilityEvaluationRecord }>(
      `/api/v1/skills/${encodeURIComponent(skillId)}/compatibility`
    );
  }
}
