export type SpecialistAgentId =
  | 'sovereign.general-assistant'
  | 'sovereign.coding-agent'
  | 'sovereign.writing-publishing-agent'
  | 'sovereign.business-email-agent'
  | 'sovereign.research-agent'
  | 'sovereign-seo-marketing-agent';

export interface EvaluationCase {
  evaluation_case_id: string;
  suite_id: string;
  case_version: number;
  title: string;
  description: string;
  input: { prompt: string };
  expected_intent: string;
  expected_risk: string;
  expected_agent: SpecialistAgentId;
  allowed_agents: string[];
  blocked_agents: string[];
  expected_skill: string;
  expected_mode: string;
  is_holdout: boolean;
  fixture_digest: string;
  created_at: string;
}

export interface CreateCaseInput {
  suite_id: string;
  title: string;
  description?: string;
  prompt: string;
  expected_intent?: string;
  expected_risk?: string;
  expected_agent: SpecialistAgentId;
  allowed_agents?: string[];
  blocked_agents?: string[];
  expected_skill?: string;
  expected_mode?: string;
  is_holdout?: boolean;
}
