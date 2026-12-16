export interface OutlineSection {
  heading: string;
  purpose: string;
  key_points: string[];
  source_ids: string[];
  estimated_length: number;
  status: string;
}

export interface OutlineRecord {
  outline_id: string;
  writing_project_id: string;
  current_revision: number;
  status: string;
  title: string;
  thesis_or_objective: string;
  sections: OutlineSection[];
  word_budget: number;
  approved_at?: string | null;
  created_at: string;
  updated_at: string;
}
