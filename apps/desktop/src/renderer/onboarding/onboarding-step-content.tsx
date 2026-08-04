import type { ReactElement } from 'react';
import type { OnboardingStepId } from './onboarding-types.js';
import { useSessionPreferences } from '../experience/session-preferences-context.js';
import {
  StatusBadge, Stack, FormField, Select, Switch, Alert,
} from '@sovereign/design-system';

interface OnboardingStepContentProps {
  readonly stepId: OnboardingStepId;
}

export function OnboardingStepContent({ stepId }: OnboardingStepContentProps): ReactElement {
  switch (stepId) {
    case 'welcome':
      return <WelcomeStep />;
    case 'privacy':
      return <PrivacyStep />;
    case 'interface':
      return <InterfaceStep />;
    case 'navigation':
      return <NavigationStep />;
    case 'finish':
      return <FinishStep />;
    default: {
      const _: never = stepId;
      return <p>Unknown step: {String(_)}</p>;
    }
  }
}

function WelcomeStep(): ReactElement {
  return (
    <Stack gap={4}>
      <p style={{ color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-400)', margin: 0 }}>
        Sovereign AI Studio is a <strong>local-first desktop AI platform</strong> for building, directing, and improving intelligent systems — entirely on your own machine.
      </p>
      <Alert intent="info">
        <strong>Current status:</strong> Phase 3, Step 17. The application shell, design system, and product interfaces are complete. The Python backend, model runtimes, agents, tools, and memory systems are not yet implemented.
      </Alert>
    </Stack>
  );
}

function PrivacyStep(): ReactElement {
  return (
    <Stack gap={4}>
      <p style={{ color: 'var(--sov-color-text-secondary)', margin: 0 }}>
        Sovereign AI Studio is built on a <strong>local-only default</strong>. Your data stays on your machine.
      </p>
      <Stack gap={2}>
        <StatusBadge intent="available" label="Local-only mode: Enabled" />
        <StatusBadge intent="offline" label="Network features: Disabled by default" />
        <StatusBadge intent="not-configured" label="Telemetry: Disabled" />
        <StatusBadge intent="not-configured" label="External providers: Disabled" />
        <StatusBadge intent="not-configured" label="Credential collection: None" />
      </Stack>
      <Alert intent="info">
        Session preferences set during this onboarding apply only to the current session. They are not stored permanently.
      </Alert>
    </Stack>
  );
}

function InterfaceStep(): ReactElement {
  const { interfaceDensity, motionPreference, showRuntimeDetails,
          setInterfaceDensity, setMotionPreference, setShowRuntimeDetails } = useSessionPreferences();

  return (
    <Stack gap={5}>
      <p style={{ color: 'var(--sov-color-text-secondary)', margin: 0 }}>
        Adjust how the interface looks and behaves. Changes apply immediately for this session.
      </p>
      <FormField label="Interface Density">
        <Select
          options={[
            { value: 'comfortable', label: 'Comfortable (default)' },
            { value: 'compact', label: 'Compact' },
          ]}
          value={interfaceDensity}
          onChange={(e) => setInterfaceDensity(e.target.value as 'comfortable' | 'compact')}
        />
      </FormField>
      <FormField label="Motion Preference">
        <Select
          options={[
            { value: 'system', label: 'System default' },
            { value: 'reduced', label: 'Reduced motion' },
          ]}
          value={motionPreference}
          onChange={(e) => setMotionPreference(e.target.value as 'system' | 'reduced')}
        />
      </FormField>
      <Switch
        label="Show runtime details"
        description="Show Electron, Chromium, and Node version information."
        checked={showRuntimeDetails}
        onChange={(e) => setShowRuntimeDetails(e.target.checked)}
      />
    </Stack>
  );
}

function NavigationStep(): ReactElement {
  return (
    <Stack gap={4}>
      <p style={{ color: 'var(--sov-color-text-secondary)', margin: 0 }}>
        The sidebar provides access to all application areas.
      </p>
      <Stack gap={2}>
        <StatusBadge intent="available" label="Dashboard — available" />
        <StatusBadge intent="available" label="Settings — available" />
        <StatusBadge intent="placeholder" label="Workspaces — Phase 3, Step 17" />
        <StatusBadge intent="placeholder" label="Agents — Phase 6" />
        <StatusBadge intent="placeholder" label="Models — Phase 5" />
        <StatusBadge intent="placeholder" label="Knowledge — Phase 8" />
        <StatusBadge intent="placeholder" label="Tools — Phase 7" />
        <StatusBadge intent="placeholder" label="Model Lab — Phase 15" />
        <StatusBadge intent="placeholder" label="Activity — Phase 4" />
      </Stack>
    </Stack>
  );
}

function FinishStep(): ReactElement {
  const { interfaceDensity, motionPreference, showRuntimeDetails } = useSessionPreferences();

  return (
    <Stack gap={4}>
      <p style={{ color: 'var(--sov-color-text-secondary)', margin: 0 }}>
        Your session preferences are set. You can change them any time in Settings.
      </p>
      <Stack gap={2}>
        <StatusBadge intent="available" label={`Density: ${interfaceDensity}`} />
        <StatusBadge intent="available" label={`Motion: ${motionPreference}`} />
        <StatusBadge intent="available" label={`Runtime details: ${showRuntimeDetails ? 'visible' : 'hidden'}`} />
      </Stack>
      <Alert intent="info">
        These preferences apply only to the current session. Persistent settings are planned for a later phase.
      </Alert>
      <p style={{ color: 'var(--sov-color-text-secondary)', fontSize: 'var(--sov-font-size-300)', margin: 0 }}>
        Explore the Dashboard to see what is ready, or visit Settings to adjust your preferences at any time.
      </p>
    </Stack>
  );
}
