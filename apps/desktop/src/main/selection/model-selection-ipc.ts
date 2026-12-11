/**
 * Typed IPC registration for Phase 8 Step 47: Model Selection & Fallback Routing.
 */
import type { IpcMain } from 'electron';

import { MODEL_SELECTION_IPC_CHANNELS } from '../../shared/model-selection-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { BackendModelSelectionClient } from './backend-model-selection-client.js';
import {
  validateCreateSelectionInput,
  validateSelectionId,
} from './model-selection-validation.js';

export function registerModelSelectionIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendModelSelectionClient(getConfig);

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.CREATE,
    async (_evt, planStepId: unknown, rawBody: unknown) => {
      try {
        return await client.create(
          validateSelectionId(planStepId, 'planStepId'),
          validateCreateSelectionInput(rawBody)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid create selection.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.GET_REQUEST,
    async (_evt, selectionRequestId: unknown) => {
      try {
        return await client.getRequest(validateSelectionId(selectionRequestId, 'selectionRequestId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionRequestId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.EVALUATE,
    async (_evt, selectionRequestId: unknown) => {
      try {
        return await client.evaluate(validateSelectionId(selectionRequestId, 'selectionRequestId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionRequestId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.GET_DECISION,
    async (_evt, selectionDecisionId: unknown) => {
      try {
        return await client.getDecision(validateSelectionId(selectionDecisionId, 'selectionDecisionId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionDecisionId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.LIST_CANDIDATES,
    async (_evt, selectionDecisionId: unknown) => {
      try {
        return await client.listCandidates(validateSelectionId(selectionDecisionId, 'selectionDecisionId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionDecisionId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.GET_FALLBACK_ROUTE,
    async (_evt, selectionDecisionId: unknown) => {
      try {
        return await client.getFallbackRoute(validateSelectionId(selectionDecisionId, 'selectionDecisionId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionDecisionId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.REFRESH,
    async (_evt, selectionDecisionId: unknown) => {
      try {
        return await client.refresh(validateSelectionId(selectionDecisionId, 'selectionDecisionId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid selectionDecisionId.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.ACCEPT_FOR_GATING,
    async (_evt, selectionDecisionId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.acceptForGating(
          validateSelectionId(selectionDecisionId, 'selectionDecisionId'),
          expectedRevision
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid acceptForGating.' };
      }
    }
  );

  ipcMain.handle(
    MODEL_SELECTION_IPC_CHANNELS.REJECT,
    async (_evt, selectionDecisionId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.reject(
          validateSelectionId(selectionDecisionId, 'selectionDecisionId'),
          expectedRevision
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid reject.' };
      }
    }
  );
}
