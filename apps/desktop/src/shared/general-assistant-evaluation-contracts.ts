import type { GeneralAssistantTaskMode } from "./general-assistant-contracts.js";

export interface GeneralAssistantEvaluationCaseResult {
  case_id: string;
  category: string;
  expected_mode: GeneralAssistantTaskMode;
  actual_mode: GeneralAssistantTaskMode;
  passed: boolean;
  details: Record<string, unknown>;
}

export interface GeneralAssistantEvaluationRunResult {
  evaluation_id: string;
  suite_name: string;
  agent_version: string;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  status: string;
  cases: GeneralAssistantEvaluationCaseResult[];
  created_at: string;
}
