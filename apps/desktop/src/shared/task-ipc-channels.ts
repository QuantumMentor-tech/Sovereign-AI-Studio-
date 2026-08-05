/**
 * Approved task and job IPC channel constants — Step 22.
 * Exactly four new channels. No event channels.
 */
export const TaskIpcChannels = {
  GET_CATALOG:  'tasks:get-catalog',
  SUBMIT_JOB:   'jobs:submit',
  GET_JOB:      'jobs:get',
  LIST_JOBS:    'jobs:list',
} as const;

export type TaskIpcChannelValue = typeof TaskIpcChannels[keyof typeof TaskIpcChannels];
