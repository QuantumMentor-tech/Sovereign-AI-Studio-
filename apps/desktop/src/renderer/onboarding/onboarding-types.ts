/**
 * Onboarding types.
 * All state is memory-only — never persisted.
 */

export type OnboardingStepId =
  | 'welcome'
  | 'privacy'
  | 'interface'
  | 'navigation'
  | 'finish';

export type OnboardingStatus =
  | 'not-started'
  | 'in-progress'
  | 'completed'
  | 'skipped';

export interface OnboardingStepDefinition {
  readonly id: OnboardingStepId;
  readonly order: number;
  readonly title: string;
  readonly shortLabel: string;
  readonly description: string;
  readonly hasPreferenceControls: boolean;
  readonly progressLabel: string;
}

export interface OnboardingState {
  readonly status: OnboardingStatus;
  readonly currentStepId: OnboardingStepId;
  readonly isOpen: boolean;
  readonly lastCompletedStepId: OnboardingStepId | null;
}

export interface OnboardingActions {
  readonly startOnboarding: () => void;
  readonly openOnboarding: () => void;
  readonly closeOnboarding: () => void;
  readonly nextStep: () => void;
  readonly previousStep: () => void;
  readonly skipOnboarding: () => void;
  readonly completeOnboarding: () => void;
  readonly restartOnboarding: () => void;
  readonly goToStep: (id: OnboardingStepId) => void;
}

export interface OnboardingContextValue extends OnboardingState, OnboardingActions {}
