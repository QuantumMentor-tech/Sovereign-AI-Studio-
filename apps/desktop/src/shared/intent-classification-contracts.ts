/**
 * Shared intent, sensitivity, complexity, and capability contracts (Phase 8 Step 44).
 */

export type IntentCategory =
  | 'general-conversation'
  | 'question-answering'
  | 'research'
  | 'coding'
  | 'writing'
  | 'editing'
  | 'summarization'
  | 'translation'
  | 'data-analysis'
  | 'planning'
  | 'business-communication'
  | 'email-assistance'
  | 'seo-marketing'
  | 'model-development'
  | 'dataset-work'
  | 'project-management'
  | 'system-configuration'
  | 'provider-configuration'
  | 'sensitive-data-handling'
  | 'unsupported'
  | 'unknown';

export type SensitivityCategory =
  | 'public'
  | 'internal'
  | 'personal'
  | 'confidential'
  | 'credential-like'
  | 'regulated-or-high-risk'
  | 'unknown';

export type ComplexityBand = 'simple' | 'moderate' | 'complex' | 'multi-stage' | 'unknown';

export type AmbiguityState =
  | 'clear'
  | 'minor-ambiguity'
  | 'clarification-recommended'
  | 'clarification-required';

export type ConfidenceLevel = 'high' | 'medium' | 'low' | 'unknown';

export interface TaskClassificationRecord {
  classification_id: string;
  task_request_id: string;
  classifier_version: string;
  primary_intent: IntentCategory;
  intent_subtype: string | null;
  complexity_band: ComplexityBand;
  ambiguity_state: AmbiguityState;
  sensitivity_category: SensitivityCategory;
  capability_requirements: string[];
  confidence: ConfidenceLevel;
  warning_codes: string[];
  created_at: string;
}
