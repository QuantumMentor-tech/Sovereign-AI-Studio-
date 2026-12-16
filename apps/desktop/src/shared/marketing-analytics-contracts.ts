export interface MarketingAnalyticsSummary {
  summary_id: string;
  project_id: string;
  source_file: string;
  data_period: string;
  metrics: Record<string, unknown>;
  missing_values_count: number;
  live_account_connected: boolean;
  created_at: string;
}
