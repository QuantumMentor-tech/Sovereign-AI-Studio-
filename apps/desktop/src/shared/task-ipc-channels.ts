/**
 * Approved task and job IPC channel constants — Step 23 (updated from Step 22).
 * Step 22: four channels. Step 23: +2 channels = 6 total (jobs namespace).
 */
export const TaskIpcChannels = {
  GET_CATALOG:  'tasks:get-catalog',
  SUBMIT_JOB:   'jobs:submit',
  GET_JOB:      'jobs:get',
  LIST_JOBS:    'jobs:list',
  // Step 23
  CANCEL_JOB:   'jobs:cancel',
  JOB_EVENT:    'jobs:event',
} as const;

export type TaskIpcChannelValue = typeof TaskIpcChannels[keyof typeof TaskIpcChannels];
