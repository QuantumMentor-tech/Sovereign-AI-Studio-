export type MvpDecision =
  | 'ready'
  | 'ready-with-noncritical-waivers'
  | 'not-ready'
  | 'invalid';

export interface MvpReadinessAssessment {
  assessment_id: string;
  run_id: string | null;
  phase_11_status: string;
  six_agents_validated: boolean;
  final_decision: MvpDecision;
  blocking_findings: unknown[];
  approved_waivers: unknown[];
  gates: Record<string, string>;
  revision: number;
  created_at: string;
}
