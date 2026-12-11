/**
 * Shared Fallback Routing contracts (Phase 8 Step 47).
 */
import type { ExecutionTargetKind, SelectionConfidence } from './model-selection-contracts.js';

export interface FallbackRouteTargetRecord {
  fallback_target_id: string;
  fallback_route_id: string;
  position: number;
  candidate_id: string;
  execution_target_kind: ExecutionTargetKind;
  execution_target_id: string;
  target_display_name: string;
  confidence: SelectionConfidence;
  triggers: string[];
  requires_step48_approval: boolean;
  privacy_implication: string;
  cost_implication: string;
}

export interface FallbackRouteRecord {
  fallback_route_id: string;
  selection_decision_id: string;
  route_confidence: SelectionConfidence;
  route_coverage: string;
  target_count: number;
  uncovered_conditions: string[];
  status: string;
  revision: number;
  created_at: string;
  updated_at: string;
  targets: FallbackRouteTargetRecord[];
}
