export const GENERAL_ASSISTANT_IPC_CHANNELS = {
  GET_STATUS: "sovereign:general-assistant:get-status",
  GET_SETTINGS: "sovereign:general-assistant:get-settings",
  UPDATE_SETTINGS: "sovereign:general-assistant:update-settings",
  RESPOND: "sovereign:general-assistant:respond",
  LIST_SESSIONS: "sovereign:general-assistant:list-sessions",
  LIST_RESPONSES: "sovereign:general-assistant:list-responses",
  LIST_TOOL_PROPOSALS: "sovereign:general-assistant:list-tool-proposals",
  APPROVE_TOOL_PROPOSAL: "sovereign:general-assistant:approve-tool-proposal",
  REJECT_TOOL_PROPOSAL: "sovereign:general-assistant:reject-tool-proposal",
  EXECUTE_TOOL_PROPOSAL: "sovereign:general-assistant:execute-tool-proposal",
  RUN_EVALUATION: "sovereign:general-assistant:run-evaluation",
} as const;
