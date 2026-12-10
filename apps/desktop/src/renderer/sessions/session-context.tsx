/**
 * Renderer-memory-only session state provider — Step 35.
 * Drafts live strictly in React memory only.
 */
import { createContext, useCallback, useContext, useMemo, useState, type ReactElement, type ReactNode } from 'react';
import type { PromptTemplate, PromptTemplateCreateRequest, PromptTemplateUpdateRequest } from '../../shared/prompt-template-contracts.js';
import type {
  GenerationPreset,
  GenerationPresetCreateRequest,
  GenerationPresetUpdateRequest,
  PresetCompatibilityResult,
} from '../../shared/generation-preset-contracts.js';
import type {
  ContextPlanResult,
  ContextPreviewRequest,
  GenerationSession,
  GenerationSessionCreateRequest,
  GenerationSessionUpdateRequest,
  SessionBridgeResult,
  SessionGenerateQueuedResult,
  SessionGenerateRequest,
  SessionMessage,
} from '../../shared/session-contracts.js';

export interface SessionContextValue {
  readonly sessions: readonly GenerationSession[];
  readonly selectedSessionId: string | null;
  readonly selectedSession: GenerationSession | null;
  readonly messages: readonly SessionMessage[];
  readonly templates: readonly PromptTemplate[];
  readonly presets: readonly GenerationPreset[];
  readonly contextPreview: ContextPlanResult | null;
  readonly presetCompatibility: PresetCompatibilityResult | null;
  readonly draftsBySession: Readonly<Record<string, string>>;
  readonly isLoading: boolean;
  readonly isGenerating: boolean;
  readonly error: string | null;
  readonly announcement: string;
  loadAll(projectId: string, options?: { search?: string; includeArchived?: boolean }): Promise<void>;
  selectSession(sessionId: string | null, force?: boolean): boolean;
  setDraft(sessionId: string, value: string): void;
  createSession(req: GenerationSessionCreateRequest): Promise<GenerationSession | null>;
  updateSession(sessionId: string, req: GenerationSessionUpdateRequest): Promise<GenerationSession | null>;
  archiveSession(sessionId: string, expectedRevision: number): Promise<void>;
  restoreSession(sessionId: string, expectedRevision: number): Promise<void>;
  loadMessages(sessionId: string): Promise<void>;
  previewContext(sessionId: string, req?: ContextPreviewRequest): Promise<ContextPlanResult | null>;
  sendMessage(sessionId: string, req: SessionGenerateRequest): Promise<SessionGenerateQueuedResult | null>;
  createTemplate(req: PromptTemplateCreateRequest): Promise<PromptTemplate | null>;
  updateTemplate(templateId: string, req: PromptTemplateUpdateRequest): Promise<PromptTemplate | null>;
  archiveTemplate(templateId: string, expectedRevision: number): Promise<void>;
  restoreTemplate(templateId: string, expectedRevision: number): Promise<void>;
  createPreset(req: GenerationPresetCreateRequest): Promise<GenerationPreset | null>;
  updatePreset(presetId: string, req: GenerationPresetUpdateRequest): Promise<GenerationPreset | null>;
  archivePreset(presetId: string, expectedRevision: number): Promise<void>;
  restorePreset(presetId: string, expectedRevision: number): Promise<void>;
  checkPresetCompatibility(presetId: string, adapterId: string): Promise<PresetCompatibilityResult | null>;
  clearError(): void;
}

const SessionCtx = createContext<SessionContextValue | null>(null);

function isBridgeError<T>(res: SessionBridgeResult<T>): res is { readonly error: string } {
  return typeof res === 'object' && res !== null && 'error' in res && typeof (res as { error: unknown }).error === 'string';
}

export function SessionProvider({ children }: { readonly children: ReactNode }): ReactElement {
  const [sessions, setSessions] = useState<readonly GenerationSession[]>([]);
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<readonly SessionMessage[]>([]);
  const [templates, setTemplates] = useState<readonly PromptTemplate[]>([]);
  const [presets, setPresets] = useState<readonly GenerationPreset[]>([]);
  const [contextPreview, setContextPreview] = useState<ContextPlanResult | null>(null);
  const [presetCompatibility, setPresetCompatibility] = useState<PresetCompatibilityResult | null>(null);
  const [draftsBySession, setDraftsBySession] = useState<Record<string, string>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [announcement, setAnnouncement] = useState('');

  const selectedSession = useMemo(
    () => sessions.find((s) => s.session_id === selectedSessionId) ?? null,
    [sessions, selectedSessionId],
  );

  const loadMessages = useCallback(async (sessionId: string) => {
    const api = window.sovereign?.sessions;
    if (!api) return;
    const res = await api.listMessages(sessionId);
    if (isBridgeError(res)) {
      setError(res.error);
      return;
    }
    setMessages(res.messages);
  }, []);

  const loadAll = useCallback(async (
    projectId: string,
    options?: { search?: string; includeArchived?: boolean },
  ) => {
    const bridge = window.sovereign;
    if (!bridge?.sessions || !bridge.promptTemplates || !bridge.generationPresets) return;
    setIsLoading(true);
    setError(null);
    try {
      const [sessRes, tplRes, presetRes] = await Promise.all([
        bridge.sessions.list({
          project_id: projectId,
          ...(options?.search ? { search: options.search } : {}),
          include_archived: Boolean(options?.includeArchived),
        }),
        bridge.promptTemplates.list({
          project_id: projectId,
          include_archived: Boolean(options?.includeArchived),
        }),
        bridge.generationPresets.list({
          project_id: projectId,
          include_archived: Boolean(options?.includeArchived),
        }),
      ]);
      if (isBridgeError(sessRes)) setError(sessRes.error);
      else setSessions(sessRes.sessions);

      if (isBridgeError(tplRes)) setError(tplRes.error);
      else setTemplates(tplRes.templates);

      if (isBridgeError(presetRes)) setError(presetRes.error);
      else setPresets(presetRes.presets);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const selectSession = useCallback((sessionId: string | null, force = false): boolean => {
    if (!force && selectedSessionId && selectedSessionId !== sessionId) {
      const currentDraft = draftsBySession[selectedSessionId] ?? '';
      if (currentDraft.trim().length > 0) {
        setAnnouncement('Unsaved draft in current session. Confirm switch or clear draft.');
        return false;
      }
    }
    setSelectedSessionId(sessionId);
    setContextPreview(null);
    if (sessionId) void loadMessages(sessionId);
    else setMessages([]);
    return true;
  }, [selectedSessionId, draftsBySession, loadMessages]);

  const setDraft = useCallback((sessionId: string, value: string) => {
    setDraftsBySession((prev) => ({ ...prev, [sessionId]: value }));
  }, []);

  const createSession = useCallback(async (req: GenerationSessionCreateRequest): Promise<GenerationSession | null> => {
    const api = window.sovereign?.sessions;
    if (!api) return null;
    setError(null);
    const res = await api.create(req);
    if (isBridgeError(res)) {
      setError(res.error);
      return null;
    }
    setSessions((prev) => [res, ...prev]);
    setSelectedSessionId(res.session_id);
    setMessages([]);
    setAnnouncement(`Created local session ${res.title}.`);
    return res;
  }, []);

  const updateSession = useCallback(async (
    sessionId: string,
    req: GenerationSessionUpdateRequest,
  ): Promise<GenerationSession | null> => {
    const api = window.sovereign?.sessions;
    if (!api) return null;
    setError(null);
    const res = await api.update(sessionId, req);
    if (isBridgeError(res)) {
      const msg = res.error.includes('409')
        ? 'Revision conflict: session was modified elsewhere. Reload and retry.'
        : res.error;
      setError(msg);
      setAnnouncement(msg);
      return null;
    }
    setSessions((prev) => prev.map((s) => (s.session_id === sessionId ? res : s)));
    setAnnouncement('Session settings saved.');
    return res;
  }, []);

  const archiveSession = useCallback(async (sessionId: string, expectedRevision: number) => {
    const api = window.sovereign?.sessions;
    if (!api) return;
    const res = await api.archive(sessionId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setSessions((prev) => prev.map((s) => (s.session_id === sessionId ? res : s)));
    setAnnouncement('Session archived.');
  }, []);

  const restoreSession = useCallback(async (sessionId: string, expectedRevision: number) => {
    const api = window.sovereign?.sessions;
    if (!api) return;
    const res = await api.restore(sessionId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setSessions((prev) => prev.map((s) => (s.session_id === sessionId ? res : s)));
    setAnnouncement('Session restored.');
  }, []);

  const previewContext = useCallback(async (
    sessionId: string,
    req: ContextPreviewRequest = {},
  ): Promise<ContextPlanResult | null> => {
    const api = window.sovereign?.sessions;
    if (!api) return null;
    setError(null);
    const res = await api.previewContext(sessionId, req);
    if (isBridgeError(res)) { setError(res.error); return null; }
    setContextPreview(res);
    return res;
  }, []);

  const sendMessage = useCallback(async (
    sessionId: string,
    req: SessionGenerateRequest,
  ): Promise<SessionGenerateQueuedResult | null> => {
    const api = window.sovereign?.sessions;
    if (!api || isGenerating) return null;
    setIsGenerating(true);
    setError(null);
    setAnnouncement('Generation queued.');
    try {
      const res = await api.generate(sessionId, req);
      if (isBridgeError(res)) {
        setError(res.error);
        setAnnouncement(`Generation failed: ${res.error}`);
        return null;
      }
      setDraftsBySession((prev) => ({ ...prev, [sessionId]: '' }));
      await loadMessages(sessionId);
      setAnnouncement('Generation request queued.');
      return res;
    } finally {
      setIsGenerating(false);
    }
  }, [isGenerating, loadMessages]);

  const createTemplate = useCallback(async (req: PromptTemplateCreateRequest): Promise<PromptTemplate | null> => {
    const api = window.sovereign?.promptTemplates;
    if (!api) return null;
    const res = await api.create(req);
    if (isBridgeError(res)) { setError(res.error); return null; }
    setTemplates((prev) => [res, ...prev]);
    setAnnouncement('Prompt template saved.');
    return res;
  }, []);

  const updateTemplate = useCallback(async (
    templateId: string,
    req: PromptTemplateUpdateRequest,
  ): Promise<PromptTemplate | null> => {
    const api = window.sovereign?.promptTemplates;
    if (!api) return null;
    const res = await api.update(templateId, req);
    if (isBridgeError(res)) { setError(res.error); return null; }
    setTemplates((prev) => prev.map((t) => (t.template_id === templateId ? res : t)));
    return res;
  }, []);

  const archiveTemplate = useCallback(async (templateId: string, expectedRevision: number) => {
    const api = window.sovereign?.promptTemplates;
    if (!api) return;
    const res = await api.archive(templateId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setTemplates((prev) => prev.map((t) => (t.template_id === templateId ? res : t)));
  }, []);

  const restoreTemplate = useCallback(async (templateId: string, expectedRevision: number) => {
    const api = window.sovereign?.promptTemplates;
    if (!api) return;
    const res = await api.restore(templateId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setTemplates((prev) => prev.map((t) => (t.template_id === templateId ? res : t)));
  }, []);

  const createPreset = useCallback(async (req: GenerationPresetCreateRequest): Promise<GenerationPreset | null> => {
    const api = window.sovereign?.generationPresets;
    if (!api) return null;
    const res = await api.create(req);
    if (isBridgeError(res)) { setError(res.error); return null; }
    setPresets((prev) => [res, ...prev]);
    setAnnouncement('Generation preset saved.');
    return res;
  }, []);

  const updatePreset = useCallback(async (
    presetId: string,
    req: GenerationPresetUpdateRequest,
  ): Promise<GenerationPreset | null> => {
    const api = window.sovereign?.generationPresets;
    if (!api) return null;
    const res = await api.update(presetId, req);
    if (isBridgeError(res)) { setError(res.error); return null; }
    setPresets((prev) => prev.map((p) => (p.preset_id === presetId ? res : p)));
    return res;
  }, []);

  const archivePreset = useCallback(async (presetId: string, expectedRevision: number) => {
    const api = window.sovereign?.generationPresets;
    if (!api) return;
    const res = await api.archive(presetId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setPresets((prev) => prev.map((p) => (p.preset_id === presetId ? res : p)));
  }, []);

  const restorePreset = useCallback(async (presetId: string, expectedRevision: number) => {
    const api = window.sovereign?.generationPresets;
    if (!api) return;
    const res = await api.restore(presetId, expectedRevision);
    if (isBridgeError(res)) { setError(res.error); return; }
    setPresets((prev) => prev.map((p) => (p.preset_id === presetId ? res : p)));
  }, []);

  const checkPresetCompatibility = useCallback(async (
    presetId: string,
    adapterId: string,
  ): Promise<PresetCompatibilityResult | null> => {
    const api = window.sovereign?.generationPresets;
    if (!api) return null;
    const res = await api.checkCompatibility(presetId, { runtime_adapter_id: adapterId });
    if (isBridgeError(res)) { setError(res.error); return null; }
    setPresetCompatibility(res);
    return res;
  }, []);

  const clearError = useCallback(() => setError(null), []);

  const value: SessionContextValue = {
    sessions,
    selectedSessionId,
    selectedSession,
    messages,
    templates,
    presets,
    contextPreview,
    presetCompatibility,
    draftsBySession,
    isLoading,
    isGenerating,
    error,
    announcement,
    loadAll,
    selectSession,
    setDraft,
    createSession,
    updateSession,
    archiveSession,
    restoreSession,
    loadMessages,
    previewContext,
    sendMessage,
    createTemplate,
    updateTemplate,
    archiveTemplate,
    restoreTemplate,
    createPreset,
    updatePreset,
    archivePreset,
    restorePreset,
    checkPresetCompatibility,
    clearError,
  };

  return <SessionCtx.Provider value={value}>{children}</SessionCtx.Provider>;
}

export function useSessions(): SessionContextValue {
  const ctx = useContext(SessionCtx);
  if (!ctx) throw new Error('useSessions must be used within SessionProvider');
  return ctx;
}
