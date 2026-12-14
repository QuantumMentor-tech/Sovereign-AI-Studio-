export type CitationStyle = "plain" | "markdown";

export interface ResearchCitationRecord {
  citation_id: string;
  source_id: string;
  citation_style: CitationStyle;
  author_display: string;
  title: string;
  publisher: string;
  published_at: string | null;
  retrieved_at: string;
  display_url: string;
  locator: string;
  created_at: string;
  formatted_text: string;
}
