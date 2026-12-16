export interface RetrievalBenchmarkRecord {
  benchmark_id: string;
  knowledge_collection_id: string;
  retrieval_mode: string;
  query_count: number;
  indexing_throughput_cps: number;
  embedding_throughput_cps: number;
  avg_latency_ms: number;
  precision_at_k: number | null;
  recall_at_k: number | null;
  mrr: number | null;
  ndcg: number | null;
  status: string;
  created_at: string;
}
