export type RetrievalMode = "keyword" | "vector" | "hybrid";

export interface ChunkingProfileRecord {
  chunking_profile_id: string;
  display_name: string;
  profile_version: string;
  target_tokens: number;
  maximum_tokens: number;
  minimum_tokens: number;
  overlap_tokens: number;
  status: string;
}

export interface HybridSearchProfileRecord {
  hybrid_profile_id: string;
  fusion_algorithm: string;
  fusion_version: string;
  keyword_weight: number;
  vector_weight: number;
  fusion_constant: number;
}
