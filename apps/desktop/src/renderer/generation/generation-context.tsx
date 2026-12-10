/**
 * Streaming generation React context — Step 36.
 * Subscribes to window.sovereign.generation.onEvent (never opens direct SSE).
 */
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useReducer,
  type ReactElement,
  type ReactNode,
} from 'react';
import type {
  GenerationBridgeResult,
  GenerationSnapshot,
  GenerationStartRequest,
} from '../../shared/generation-contracts.js';
import {
  generationReducer,
  INITIAL_GENERATION_STATE,
  type ActiveGenerationView,
  type StreamConnectionState,
} from './generation-reducer.js';

export interface GenerationContextValue {
  readonly activeBySession: Readonly<Record<string, ActiveGenerationView>>;
  readonly connectionState: StreamConnectionState;
  readonly announcement: string;
  startStream(sessionId: string, request: GenerationStartRequest): Promise<GenerationSnapshot | null>;
  cancelGeneration(generationRunId: string): Promise<GenerationSnapshot | null>;
  refreshSnapshot(generationRunId: string): Promise<GenerationSnapshot | null>;
  clearSessionView(sessionId: string): void;
}

const GenerationCtx = createContext<GenerationContextValue | null>(null);

function isErrorResult<T>(res: GenerationBridgeResult<T>): res is { readonly error: string } {
  return typeof res === 'object' && res !== null && 'error' in res && typeof (res as { error: unknown }).error === 'string';
}

export function GenerationProvider({
  children,
  onGenerationCompleted,
}: {
  readonly children: ReactNode;
  readonly onGenerationCompleted?: (sessionId: string) => void;
}): ReactElement {
  const [state, dispatch] = useReducer(generationReducer, INITIAL_GENERATION_STATE);

  useEffect(() => {
    const api = window.sovereign?.generation;
    if (!api?.onEvent) return;
    return api.onEvent((ev) => {
      dispatch({ type: 'EVENT_RECEIVED', event: ev });
      if (ev.event_type === 'generation.completed' && onGenerationCompleted) {
        onGenerationCompleted(ev.session_id);
      }
    });
  }, [onGenerationCompleted]);

  const startStream = useCallback(async (
    sessionId: string,
    request: GenerationStartRequest,
  ): Promise<GenerationSnapshot | null> => {
    const api = window.sovereign?.generation;
    if (!api) return null;
    const res = await api.start(sessionId, request);
    if (isErrorResult(res)) return null;
    dispatch({ type: 'STARTED_SNAPSHOT', snapshot: res });
    return res;
  }, []);

  const cancelGeneration = useCallback(async (
    generationRunId: string,
  ): Promise<GenerationSnapshot | null> => {
    const api = window.sovereign?.generation;
    if (!api) return null;
    const res = await api.cancel(generationRunId);
    if (isErrorResult(res)) return null;
    dispatch({ type: 'RECONCILED_SNAPSHOT', snapshot: res });
    return res;
  }, []);

  const refreshSnapshot = useCallback(async (
    generationRunId: string,
  ): Promise<GenerationSnapshot | null> => {
    const api = window.sovereign?.generation;
    if (!api) return null;
    dispatch({ type: 'CONNECTION_CHANGED', connectionState: 'reconciling' });
    const res = await api.get(generationRunId);
    if (isErrorResult(res)) return null;
    dispatch({ type: 'RECONCILED_SNAPSHOT', snapshot: res });
    return res;
  }, []);

  const clearSessionView = useCallback((sessionId: string) => {
    dispatch({ type: 'CLEAR_SESSION', sessionId });
  }, []);

  return (
    <GenerationCtx.Provider
      value={{
        activeBySession: state.activeBySession,
        connectionState: state.connectionState,
        announcement: state.announcement,
        startStream,
        cancelGeneration,
        refreshSnapshot,
        clearSessionView,
      }}
    >
      {children}
    </GenerationCtx.Provider>
  );
}

export function useGeneration(): GenerationContextValue {
  const ctx = useContext(GenerationCtx);
  if (!ctx) throw new Error('useGeneration must be used within GenerationProvider');
  return ctx;
}
