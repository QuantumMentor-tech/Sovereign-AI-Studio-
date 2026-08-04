import type { ReactElement } from 'react';
import type { OnboardingStepId } from './onboarding-types.js';
import { ONBOARDING_STEPS } from './onboarding-steps.js';

interface OnboardingProgressProps {
  readonly currentStepId: OnboardingStepId;
}

export function OnboardingProgress({ currentStepId }: OnboardingProgressProps): ReactElement {
  return (
    <nav aria-label="Onboarding progress" className="sov-onboarding-progress">
      <ol className="sov-onboarding-progress__list">
        {ONBOARDING_STEPS.map((step) => {
          const isCurrent = step.id === currentStepId;
          const currentIdx = ONBOARDING_STEPS.findIndex((s) => s.id === currentStepId);
          const isCompleted = step.order < (currentIdx >= 0 ? currentIdx + 1 : 1);

          return (
            <li
              key={step.id}
              aria-current={isCurrent ? 'step' : undefined}
              className={[
                'sov-onboarding-progress__step',
                isCurrent && 'sov-onboarding-progress__step--current',
                isCompleted && 'sov-onboarding-progress__step--completed',
              ].filter(Boolean).join(' ')}
            >
              <span className="sov-onboarding-progress__number" aria-hidden="true">
                {isCompleted ? '✓' : step.order}
              </span>
              <span className="sov-onboarding-progress__label">
                {step.shortLabel}
                {isCurrent && (
                  <span className="sov-visually-hidden"> (current step)</span>
                )}
                {isCompleted && (
                  <span className="sov-visually-hidden"> (completed)</span>
                )}
              </span>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
