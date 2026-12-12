import React, { createContext, useCallback, useContext, useState } from "react";
import type {
  ToolCompatibilityRecord,
  ToolRegistryHealth,
  ToolSummary,
  ToolValidationRecord,
} from "../../shared/tool-contracts.js";
import type { ToolVersionRecord } from "../../shared/tool-manifest-contracts.js";
import type { ToolProtocolInfo } from "../../shared/tool-protocol-contracts.js";

export interface ToolsContextValue {
  tools: ToolSummary[];
  selectedTool: ToolSummary | null;
  versions: ToolVersionRecord[];
  compatibility: ToolCompatibilityRecord | null;
  validation: ToolValidationRecord | null;
  protocol: ToolProtocolInfo | null;
  health: ToolRegistryHealth | null;
  loading: boolean;
  error: string | null;
  refreshAll: () => Promise<void>;
  selectTool: (toolId: string) => Promise<void>;
  enableTool: (toolId: string, revision: number) => Promise<void>;
  disableTool: (toolId: string, revision: number) => Promise<void>;
  validateTool: (toolId: string) => Promise<void>;
}

const ToolsContext = createContext<ToolsContextValue | null>(null);

export function ToolsProvider({ children }: { children: React.ReactNode }) {
  const [tools, setTools] = useState<ToolSummary[]>([]);
  const [selectedTool, setSelectedTool] = useState<ToolSummary | null>(null);
  const [versions, setVersions] = useState<ToolVersionRecord[]>([]);
  const [compatibility, setCompatibility] = useState<ToolCompatibilityRecord | null>(null);
  const [validation, setValidation] = useState<ToolValidationRecord | null>(null);
  const [protocol, setProtocol] = useState<ToolProtocolInfo | null>(null);
  const [health, setHealth] = useState<ToolRegistryHealth | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.tools;

  const refreshAll = useCallback(async () => {
    if (!bridge) return;
    setLoading(true);
    setError(null);
    const [listRes, protoRes, healthRes] = await Promise.all([
      bridge.list(),
      bridge.getProtocol(),
      bridge.getRegistryHealth(),
    ]);
    setLoading(false);
    if (!listRes.ok || !listRes.data) {
      setError(listRes.error ?? "Failed to load tool registry.");
      return;
    }
    setTools(listRes.data.tools);
    if (protoRes.ok && protoRes.data) setProtocol(protoRes.data);
    if (healthRes.ok && healthRes.data) setHealth(healthRes.data.health);
  }, [bridge]);

  const selectTool = useCallback(
    async (toolId: string) => {
      if (!bridge) return;
      setLoading(true);
      setError(null);
      const [toolRes, verRes, compatRes] = await Promise.all([
        bridge.get(toolId),
        bridge.listVersions(toolId),
        bridge.getCompatibility(toolId),
      ]);
      setLoading(false);
      if (!toolRes.ok || !toolRes.data) {
        setError(toolRes.error ?? "Failed to load tool details.");
        return;
      }
      setSelectedTool(toolRes.data.tool);
      if (verRes.ok && verRes.data) setVersions(verRes.data.versions);
      if (compatRes.ok && compatRes.data) setCompatibility(compatRes.data.compatibility);
    },
    [bridge]
  );

  const enableTool = useCallback(
    async (toolId: string, revision: number) => {
      if (!bridge) return;
      const res = await bridge.enable(toolId, revision);
      if (!res.ok) {
        setError(res.error ?? "Failed to enable tool.");
        return;
      }
      await refreshAll();
      await selectTool(toolId);
    },
    [bridge, refreshAll, selectTool]
  );

  const disableTool = useCallback(
    async (toolId: string, revision: number) => {
      if (!bridge) return;
      const res = await bridge.disable(toolId, revision);
      if (!res.ok) {
        setError(res.error ?? "Failed to disable tool.");
        return;
      }
      await refreshAll();
      await selectTool(toolId);
    },
    [bridge, refreshAll, selectTool]
  );

  const validateTool = useCallback(
    async (toolId: string) => {
      if (!bridge) return;
      const res = await bridge.validate(toolId);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Tool validation failed.");
        return;
      }
      setValidation(res.data.validation);
    },
    [bridge]
  );

  return (
    <ToolsContext.Provider
      value={{
        tools,
        selectedTool,
        versions,
        compatibility,
        validation,
        protocol,
        health,
        loading,
        error,
        refreshAll,
        selectTool,
        enableTool,
        disableTool,
        validateTool,
      }}
    >
      {children}
    </ToolsContext.Provider>
  );
}

export function useTools(): ToolsContextValue {
  const ctx = useContext(ToolsContext);
  if (!ctx) throw new Error("useTools must be used inside ToolsProvider.");
  return ctx;
}
