/**
 * Shared Skill Manifest contracts (Phase 8 Step 46).
 */
import type { AgentRiskLevel } from './agent-registry-contracts.js';

export type SkillStatus = 'available' | 'unavailable' | 'future' | 'invalid' | 'deprecated';

export interface SkillDefinitionRecord {
  skill_id: string;
  display_name: string;
  description: string;
  skill_category: string;
  current_version: string;
  status: SkillStatus;
  risk_level: AgentRiskLevel;
  created_by: string;
  created_at: string;
  updated_at: string;
  manifest: Record<string, unknown>;
  manifest_checksum: string;
}

export interface SkillVersionRecord {
  skill_version_id: string;
  skill_id: string;
  version: string;
  manifest_json: string;
  manifest_checksum: string;
  status: string;
  created_at: string;
  superseded_at: string | null;
}
