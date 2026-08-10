/**
 * Model discovery IPC channel constants — Step 32.
 * Nine typed operations. No generic filesystem proxy.
 */
export const ModelDiscoveryIpcChannels = {
  SELECT_SOURCE: 'models:discovery-select-source',
  START: 'models:discovery-start',
  LIST_RUNS: 'models:discovery-list-runs',
  GET_RUN: 'models:discovery-get-run',
  LIST_CANDIDATES: 'models:discovery-list-candidates',
  REGISTER_CANDIDATE: 'models:discovery-register-candidate',
  IGNORE_CANDIDATE: 'models:discovery-ignore-candidate',
  REFRESH_SOURCE: 'models:discovery-refresh-source',
  GET_METADATA: 'models:discovery-get-metadata',
} as const;

export type ModelDiscoveryIpcChannel =
  (typeof ModelDiscoveryIpcChannels)[keyof typeof ModelDiscoveryIpcChannels];
