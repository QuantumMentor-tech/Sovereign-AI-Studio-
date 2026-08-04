import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import type { NavigationRouteId } from '../navigation/navigation-types.js';
import { Card, Button, Stack, Alert } from '@sovereign/design-system';
import { useOnboarding } from '../onboarding/onboarding-context.js';
import { useSessionPreferences } from '../experience/session-preferences-context.js';
import { OnboardingDialog } from '../onboarding/onboarding-dialog.js';
import { ReadinessGrid } from './readiness-grid.js';
import { SetupChecklist } from './setup-checklist.js';
import { QuickNavigation } from './quick-navigation.js';
import { PrivacySummary } from './privacy-summary.js';
import { RuntimeSummary } from './runtime-summary.js';

interface DashboardPageProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
  readonly onNavigate: (id: NavigationRouteId) => void;
}

export function DashboardPage({ runtimeInfo, onNavigate }: DashboardPageProps): ReactElement {
  const { status, isOpen, startOnboarding, openOnboarding } = useOnboarding();
  const { showRuntimeDetails } = useSessionPreferences();

  const onboardingLabel =
    status === 'not-started'  ? 'Start guided setup' :
    status === 'in-progress'  ? 'Continue guided setup' :
    status === 'completed'    ? 'Review setup' :
                                'Reopen guided setup';

  return (
    <section aria-labelledby="dashboard-heading" className="sov-dashboard" data-sov-page="dashboard" data-sov-page-heading="dashboard-heading">
      {/* Onboarding dialog is mounted here and controlled by context */}
      <OnboardingDialog />

      <Stack gap={8}>
        {/* Welcome */}
        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={4}>
              <div>
                <h2 id="dashboard-heading" style={{ fontSize: 'var(--sov-font-size-700)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)', margin: 0 }}>
                  Sovereign AI Studio
                </h2>
                <p style={{ color: 'var(--sov-color-text-tertiary)', margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-400)' }}>
                  Local-first AI workspace
                </p>
              </div>
              <Alert intent="info">
                <strong>Phase 3, Step 17</strong> — Dashboard, onboarding, and settings interfaces are active. Python backend, model runtimes, agents, tools, and memory are not yet implemented.
              </Alert>
            </Stack>
          </Card.Body>
        </Card>

        {/* Guided Setup */}
        <Card variant="raised" padding="md">
          <Card.Body>
            <Stack gap={4}>
              <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-500)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}>
                Guided Setup
              </h3>
              <p style={{ margin: 0, color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-300)' }}>
                Follow the five-step introduction to Sovereign AI Studio, privacy, and session preferences.
              </p>
              <div>
                <Button
                  variant="primary"
                  onClick={status === 'not-started' ? startOnboarding : openOnboarding}
                  data-sov-action="start-onboarding"
                >
                  {onboardingLabel}
                </Button>
              </div>
            </Stack>
          </Card.Body>
        </Card>

        {/* Readiness overview */}
        <section aria-labelledby="readiness-heading">
          <h3 id="readiness-heading" style={{ margin: '0 0 var(--sov-space-4)', fontSize: 'var(--sov-font-size-400)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)', textTransform: 'uppercase', letterSpacing: 'var(--sov-letter-spacing-label)' }}>
            System Readiness
          </h3>
          <ReadinessGrid />
        </section>

        {/* Setup checklist */}
        <SetupChecklist />

        {/* Quick navigation */}
        <QuickNavigation onNavigate={onNavigate} />

        {/* Privacy summary */}
        <PrivacySummary />

        {/* Runtime summary — respects preference */}
        {showRuntimeDetails && runtimeInfo !== null && (
          <RuntimeSummary runtimeInfo={runtimeInfo} />
        )}
        {!showRuntimeDetails && (
          <p style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', margin: 0 }}>
            Runtime details hidden. Enable in Settings → General.
          </p>
        )}
      </Stack>
    </section>
  );
}
