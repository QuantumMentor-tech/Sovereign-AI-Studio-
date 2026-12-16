export interface MarketingCampaignBrief {
  campaign_brief_id: string;
  project_id: string;
  campaign_name: string;
  goal: string;
  audience: string;
  message: string;
  channels: string[];
  budget_placeholder: string;
  consent_requirements: string;
  risk: string;
  revision: number;
  created_at: string;
}
