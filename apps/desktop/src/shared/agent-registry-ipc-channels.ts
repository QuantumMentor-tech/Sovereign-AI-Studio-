/**
 * Typed IPC channel constants for Phase 8 Step 46: Agent Registry & Skill Manifests.
 * No execute channel exists.
 */

export const AGENT_REGISTRY_IPC_CHANNELS = {
  LIST_AGENTS: 'sovereign:agents:list',
  GET_AGENT: 'sovereign:agents:get',
  LIST_AGENT_VERSIONS: 'sovereign:agents:listVersions',
  GET_AGENT_COMPATIBILITY: 'sovereign:agents:getCompatibility',
  ENABLE_AGENT: 'sovereign:agents:enable',
  DISABLE_AGENT: 'sovereign:agents:disable',
  LIST_AGENT_SKILLS: 'sovereign:agents:listSkills',
  ASSIGN_SKILL: 'sovereign:agents:assignSkill',
  UNASSIGN_SKILL: 'sovereign:agents:unassignSkill',
  LIST_SKILLS: 'sovereign:skills:list',
  GET_SKILL: 'sovereign:skills:get',
  LIST_SKILL_VERSIONS: 'sovereign:skills:listVersions',
  GET_SKILL_COMPATIBILITY: 'sovereign:skills:getCompatibility',
} as const;
