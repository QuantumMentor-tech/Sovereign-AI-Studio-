export const TOOL_IPC_CHANNELS = {
  LIST: "sovereign:tools:list",
  GET: "sovereign:tools:get",
  LIST_VERSIONS: "sovereign:tools:list-versions",
  GET_COMPATIBILITY: "sovereign:tools:get-compatibility",
  ENABLE: "sovereign:tools:enable",
  DISABLE: "sovereign:tools:disable",
  VALIDATE: "sovereign:tools:validate",
  GET_PROTOCOL: "sovereign:tools:get-protocol",
  GET_REGISTRY_HEALTH: "sovereign:tools:get-registry-health",
  GET_INVOCATION: "sovereign:tools:get-invocation",
} as const;
