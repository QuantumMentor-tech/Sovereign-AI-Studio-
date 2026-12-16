export interface EmbeddingModelRecord {
  embedding_model_id: string;
  display_name: string;
  adapter_id: string;
  model_revision: string;
  vector_dimension: number;
  maximum_input_tokens: number;
  tokenizer_id: string;
  supported_pooling: string[];
  normalization_policy: string;
  is_test_adapter: boolean;
  validated: boolean;
  user_approved: boolean;
  status: string;
}

export interface EmbeddingProfileRecord {
  embedding_profile_id: string;
  embedding_model_id: string;
  model_revision: string;
  adapter_id: string;
  adapter_version: string;
  tokenizer_id: string;
  pooling_strategy: string;
  maximum_input_tokens: number;
  vector_dimension: number;
  vector_dtype: string;
  normalize_vectors: boolean;
  batch_size: number;
  device_mode: string;
  status: string;
  revision: number;
}
