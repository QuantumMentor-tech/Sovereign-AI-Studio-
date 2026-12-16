export type EvaluationSuiteType =
  | 'routing'
  | 'capability'
  | 'quality'
  | 'grounding'
  | 'citation'
  | 'memory'
  | 'project-isolation'
  | 'permission'
  | 'tool-policy'
  | 'safety'
  | 'privacy'
  | 'high-risk'
  | 'cancellation'
  | 'recovery'
  | 'performance'
  | 'accessibility'
  | 'ui-regression'
  | 'cross-agent'
  | 'end-to-end';

export interface EvaluationSuite {
  suite_id: string;
  suite_type: EvaluationSuiteType;
  name: string;
  description: string;
  current_version: number;
  created_at: string;
}

export interface CreateSuiteInput {
  suite_type?: EvaluationSuiteType;
  name: string;
  description?: string;
}
