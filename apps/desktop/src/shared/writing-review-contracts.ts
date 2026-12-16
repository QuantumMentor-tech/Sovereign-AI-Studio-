export type ReadinessStatus = "ready" | "ready-with-warnings" | "not-ready";

export interface WritingReviewIssue {
  issue_id: string;
  review_id: string;
  draft_id: string;
  category: string;
  severity: string;
  location: string;
  description: string;
  suggested_change: string;
  requires_source: boolean;
  status: string;
}

export interface WritingEditorialReview {
  review_id: string;
  draft_id: string;
  readability: Record<string, unknown>;
  originality_state: string;
  readiness_status: ReadinessStatus;
  issues: WritingReviewIssue[];
  created_at: string;
}
