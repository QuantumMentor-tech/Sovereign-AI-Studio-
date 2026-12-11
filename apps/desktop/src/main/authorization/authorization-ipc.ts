/**
 * Typed IPC registration for Phase 8 Step 48 Authorization & Approval Gates.
 */
import type { IpcMain } from 'electron';

import { AUTHORIZATION_IPC_CHANNELS } from '../../shared/authorization-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { validateApproveInput, validateAuthId } from './authorization-validation.js';
import { BackendAuthorizationClient } from './backend-authorization-client.js';

export function registerAuthorizationIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendAuthorizationClient(getConfig);

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.CREATE,
    async (_evt, planStepId: unknown, selectionDecisionId: unknown) => {
      try {
        return await client.create(
          validateAuthId(planStepId, 'planStepId'),
          validateAuthId(selectionDecisionId, 'selectionDecisionId')
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid create auth.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.LIST_APPROVALS,
    async (_evt, query?: Record<string, unknown>) => client.listApprovals(query as never)
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.GET_APPROVAL,
    async (_evt, approvalRequestId: unknown) => {
      try {
        return await client.getApproval(validateAuthId(approvalRequestId, 'approvalRequestId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid approvalRequestId.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.APPROVE,
    async (_evt, approvalRequestId: unknown, rawBody: unknown) => {
      try {
        return await client.approve(
          validateAuthId(approvalRequestId, 'approvalRequestId'),
          validateApproveInput(rawBody)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid approve request.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.DENY,
    async (_evt, approvalRequestId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.deny(
          validateAuthId(approvalRequestId, 'approvalRequestId'),
          expectedRevision
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid deny request.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.REVOKE_APPROVAL,
    async (_evt, approvalRequestId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.revokeApproval(
          validateAuthId(approvalRequestId, 'approvalRequestId'),
          expectedRevision
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid revoke request.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.GET_GRANT,
    async (_evt, grantId: unknown) => {
      try {
        return await client.getGrant(validateAuthId(grantId, 'authorizationGrantId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid grantId.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.REVOKE_GRANT,
    async (_evt, grantId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.revokeGrant(
          validateAuthId(grantId, 'authorizationGrantId'),
          expectedRevision
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid revoke grant.' };
      }
    }
  );

  ipcMain.handle(
    AUTHORIZATION_IPC_CHANNELS.REFRESH_GRANT,
    async (_evt, grantId: unknown) => {
      try {
        return await client.refreshGrant(validateAuthId(grantId, 'authorizationGrantId'));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid refresh grant.' };
      }
    }
  );

  ipcMain.handle(AUTHORIZATION_IPC_CHANNELS.GET_POLICIES, async () => client.getPolicies());
}
