import {
  createContext,
  useCallback,
  useContext,
  useState,
  type ReactElement,
  type ReactNode,
} from 'react';
import type {
  OnboardingContextValue,
  OnboardingState,
  OnboardingStepId,
} from './onboarding-types.js';
import {
  FIRST_STEP_ID,
  LAST_STEP_ID,
  STEP_IDS,
  getNextStepId,
  getPreviousStepId,
} from './onboarding-steps.js';

const INITIAL_STATE: OnboardingState = {
  status: 'not-started',
  currentStepId: FIRST_STEP_ID,
  isOpen: false,
  lastCompletedStepId: null,
};

const OnboardingContext = createContext<OnboardingContextValue | null>(null);

export function OnboardingProvider({ children }: { children: ReactNode }): ReactElement {
  const [state, setState] = useState<OnboardingState>(INITIAL_STATE);

  const startOnboarding = useCallback(() => {
    setState({ status: 'in-progress', currentStepId: FIRST_STEP_ID, isOpen: true, lastCompletedStepId: null });
  }, []);

  const openOnboarding = useCallback(() => {
    setState((prev) => ({
      ...prev,
      isOpen: true,
      status: prev.status === 'not-started' ? 'in-progress' : prev.status,
    }));
  }, []);

  const closeOnboarding = useCallback(() => {
    setState((prev) => ({ ...prev, isOpen: false }));
  }, []);

  const nextStep = useCallback(() => {
    setState((prev) => {
      const next = getNextStepId(prev.currentStepId);
      if (next === null) return prev;
      return { ...prev, currentStepId: next, lastCompletedStepId: prev.currentStepId };
    });
  }, []);

  const previousStep = useCallback(() => {
    setState((prev) => {
      const prev2 = getPreviousStepId(prev.currentStepId);
      if (prev2 === null) return prev;
      return { ...prev, currentStepId: prev2 };
    });
  }, []);

  const skipOnboarding = useCallback(() => {
    setState((prev) => ({ ...prev, status: 'skipped', isOpen: false }));
  }, []);

  const completeOnboarding = useCallback(() => {
    setState((prev) => ({
      ...prev,
      status: 'completed',
      isOpen: false,
      lastCompletedStepId: LAST_STEP_ID,
    }));
  }, []);

  const restartOnboarding = useCallback(() => {
    setState({ status: 'in-progress', currentStepId: FIRST_STEP_ID, isOpen: true, lastCompletedStepId: null });
  }, []);

  const goToStep = useCallback((id: OnboardingStepId) => {
    if (!STEP_IDS.includes(id)) return;
    setState((prev) => ({ ...prev, currentStepId: id }));
  }, []);

  const value: OnboardingContextValue = {
    ...state,
    startOnboarding,
    openOnboarding,
    closeOnboarding,
    nextStep,
    previousStep,
    skipOnboarding,
    completeOnboarding,
    restartOnboarding,
    goToStep,
  };

  return (
    <OnboardingContext.Provider value={value}>
      {children}
    </OnboardingContext.Provider>
  );
}

export function useOnboarding(): OnboardingContextValue {
  const ctx = useContext(OnboardingContext);
  if (ctx === null) throw new Error('useOnboarding must be used within OnboardingProvider');
  return ctx;
}
