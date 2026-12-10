/**
 * Typed IPC channel constants for Model Benchmarking — Step 37.
 */
export const BenchmarkIpcChannels = {
  LIST_SUITES: 'sovereign:benchmarks:list-suites',
  START: 'sovereign:benchmarks:start',
  LIST: 'sovereign:benchmarks:list',
  GET: 'sovereign:benchmarks:get',
  CANCEL: 'sovereign:benchmarks:cancel',
  GET_PROFILE_SUMMARY: 'sovereign:benchmarks:get-profile-summary',
  GET_CALIBRATIONS: 'sovereign:benchmarks:get-calibrations',
  REFRESH_ESTIMATE: 'sovereign:benchmarks:refresh-estimate',
  COMPARE: 'sovereign:benchmarks:compare',
} as const;
