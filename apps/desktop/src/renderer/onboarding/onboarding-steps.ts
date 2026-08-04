import type { OnboardingStepDefinition, OnboardingStepId } from './onboarding-types.js';

/** Single source of truth for all onboarding step metadata. */
export const ONBOARDING_STEPS: readonly OnboardingStepDefinition[] = [
  {
    id: 'welcome',
    order: 1,
    title: 'Welcome to Sovereign AI Studio',
    shortLabel: 'Welcome',
    description: 'Discover what Sovereign AI Studio is and where it stands today.',
    hasPreferenceControls: false,
    progressLabel: 'Step 1 of 5: Welcome',
  },
  {
    id: 'privacy',
    order: 2,
    title: 'Your Privacy, Your Control',
    shortLabel: 'Privacy',
    description: 'Understand the local-first privacy model built into Sovereign AI Studio.',
    hasPreferenceControls: false,
    progressLabel: 'Step 2 of 5: Privacy',
  },
  {
    id: 'interface',
    order: 3,
    title: 'Interface Preferences',
    shortLabel: 'Preferences',
    description: 'Choose interface settings for this session. Changes apply immediately.',
    hasPreferenceControls: true,
    progressLabel: 'Step 3 of 5: Interface Preferences',
  },
  {
    id: 'navigation',
    order: 4,
    title: 'Navigating the Application',
    shortLabel: 'Navigation',
    description: 'Learn where features live and what is available today.',
    hasPreferenceControls: false,
    progressLabel: 'Step 4 of 5: Navigation',
  },
  {
    id: 'finish',
    order: 5,
    title: 'Setup Complete',
    shortLabel: 'Finish',
    description: 'Review your session preferences and explore the application.',
    hasPreferenceControls: false,
    progressLabel: 'Step 5 of 5: Finish',
  },
] as const;

export const STEP_IDS: readonly OnboardingStepId[] = ONBOARDING_STEPS.map((s) => s.id);
export const FIRST_STEP_ID: OnboardingStepId = ONBOARDING_STEPS[0]!.id;
export const LAST_STEP_ID: OnboardingStepId = ONBOARDING_STEPS[ONBOARDING_STEPS.length - 1]!.id;

export function getStepById(id: OnboardingStepId): OnboardingStepDefinition | undefined {
  return ONBOARDING_STEPS.find((s) => s.id === id);
}

export function getNextStepId(id: OnboardingStepId): OnboardingStepId | null {
  const idx = STEP_IDS.indexOf(id);
  if (idx === -1 || idx >= STEP_IDS.length - 1) return null;
  return STEP_IDS[idx + 1] ?? null;
}

export function getPreviousStepId(id: OnboardingStepId): OnboardingStepId | null {
  const idx = STEP_IDS.indexOf(id);
  if (idx <= 0) return null;
  return STEP_IDS[idx - 1] ?? null;
}
