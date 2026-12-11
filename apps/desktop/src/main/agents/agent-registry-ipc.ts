/**
 * Typed IPC registration for Phase 8 Step 46: Agent Registry & Skill Manifests.
 */
import type { IpcMain } from 'electron';

import type { AssignmentType } from '../../shared/agent-registry-contracts.js';
import { AGENT_REGISTRY_IPC_CHANNELS } from '../../shared/agent-registry-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { BackendAgentRegistryClient } from './backend-agent-registry-client.js';

function validateSlug(raw: unknown, label: string): string {
  if (typeof raw !== 'string' || !raw.trim() || raw.length > 120) {
    throw new Error(`Invalid ${label}.`);
  }
  return raw.trim();
}

export function registerAgentRegistryIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendAgentRegistryClient(getConfig);

  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENTS, async () => client.listAgents());
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.GET_AGENT, async (_evt, agentId: unknown) => {
    try {
      return await client.getAgent(validateSlug(agentId, 'agentId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid agentId.' };
    }
  });
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENT_VERSIONS, async (_evt, agentId: unknown) => {
    try {
      return await client.listAgentVersions(validateSlug(agentId, 'agentId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid agentId.' };
    }
  });
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.GET_AGENT_COMPATIBILITY, async (_evt, agentId: unknown) => {
    try {
      return await client.getAgentCompatibility(validateSlug(agentId, 'agentId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid agentId.' };
    }
  });
  ipcMain.handle(
    AGENT_REGISTRY_IPC_CHANNELS.ENABLE_AGENT,
    async (_evt, agentId: unknown, confirmHighRisk?: boolean) => {
      try {
        return await client.enableAgent(validateSlug(agentId, 'agentId'), Boolean(confirmHighRisk));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid enableAgent.' };
      }
    }
  );
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.DISABLE_AGENT, async (_evt, agentId: unknown) => {
    try {
      return await client.disableAgent(validateSlug(agentId, 'agentId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid agentId.' };
    }
  });
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.LIST_AGENT_SKILLS, async (_evt, agentId: unknown) => {
    try {
      return await client.listAgentSkills(validateSlug(agentId, 'agentId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid agentId.' };
    }
  });
  ipcMain.handle(
    AGENT_REGISTRY_IPC_CHANNELS.ASSIGN_SKILL,
    async (_evt, agentId: unknown, skillId: unknown, assignmentType?: AssignmentType) => {
      try {
        return await client.assignSkill(
          validateSlug(agentId, 'agentId'),
          validateSlug(skillId, 'skillId'),
          assignmentType ?? 'optional'
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid assignSkill.' };
      }
    }
  );
  ipcMain.handle(
    AGENT_REGISTRY_IPC_CHANNELS.UNASSIGN_SKILL,
    async (_evt, agentId: unknown, skillId: unknown) => {
      try {
        return await client.unassignSkill(
          validateSlug(agentId, 'agentId'),
          validateSlug(skillId, 'skillId')
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid unassignSkill.' };
      }
    }
  );

  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.LIST_SKILLS, async () => client.listSkills());
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.GET_SKILL, async (_evt, skillId: unknown) => {
    try {
      return await client.getSkill(validateSlug(skillId, 'skillId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid skillId.' };
    }
  });
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.LIST_SKILL_VERSIONS, async (_evt, skillId: unknown) => {
    try {
      return await client.listSkillVersions(validateSlug(skillId, 'skillId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid skillId.' };
    }
  });
  ipcMain.handle(AGENT_REGISTRY_IPC_CHANNELS.GET_SKILL_COMPATIBILITY, async (_evt, skillId: unknown) => {
    try {
      return await client.getSkillCompatibility(validateSlug(skillId, 'skillId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid skillId.' };
    }
  });
}
