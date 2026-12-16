export type ActionItemStatus =
  | "proposed"
  | "confirmed"
  | "in-progress"
  | "completed"
  | "cancelled"
  | "blocked";

export interface BusinessActionItem {
  action_item_id: string;
  project_id: string;
  source_type: string;
  source_id: string;
  title: string;
  description: string;
  owner?: string | null;
  due_date?: string | null;
  priority: string;
  status: ActionItemStatus;
  confidence: number;
  verification_state: string;
  revision: number;
  created_at: string;
  updated_at: string;
}
