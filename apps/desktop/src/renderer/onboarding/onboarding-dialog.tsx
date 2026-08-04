import type { ReactElement } from 'react';
import { Dialog, Button, Stack, Inline } from '@sovereign/design-system';
import { useOnboarding } from './onboarding-context.js';
import { OnboardingProgress } from './onboarding-progress.js';
import { OnboardingStepContent } from './onboarding-step-content.js';
import { getStepById, LAST_STEP_ID, FIRST_STEP_ID } from './onboarding-steps.js';

export function OnboardingDialog(): ReactElement {
  const {
    isOpen,
    currentStepId,
    status,
    closeOnboarding,
    nextStep,
    previousStep,
    skipOnboarding,
    completeOnboarding,
    restartOnboarding,
  } = useOnboarding();

  const currentStep = getStepById(currentStepId);
  const isFirst = currentStepId === FIRST_STEP_ID;
  const isLast = currentStepId === LAST_STEP_ID;
  const isDone = status === 'completed' || status === 'skipped';

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(open) => { if (!open) closeOnboarding(); }}
      title={currentStep?.title ?? 'Getting Started'}
      description={currentStep?.description}
      size="md"
      closeLabel="Close"
      allowEscapeClose={true}
      footer={
        <Inline justify="space-between" gap={3} wrap={false}>
          <div>
            {!isDone && (
              <Button variant="ghost" size="sm" onClick={skipOnboarding}>
                Skip for now
              </Button>
            )}
            {isDone && (
              <Button variant="ghost" size="sm" onClick={restartOnboarding}>
                Restart setup
              </Button>
            )}
          </div>
          <Inline gap={3} wrap={false}>
            {!isFirst && !isDone && (
              <Button variant="secondary" size="sm" onClick={previousStep}>
                Back
              </Button>
            )}
            {!isLast && !isDone && (
              <Button variant="primary" size="sm" onClick={nextStep}>
                Next
              </Button>
            )}
            {isLast && !isDone && (
              <Button variant="primary" size="sm" onClick={completeOnboarding}>
                Finish
              </Button>
            )}
            {isDone && (
              <Button variant="primary" size="sm" onClick={closeOnboarding}>
                Close
              </Button>
            )}
          </Inline>
        </Inline>
      }
    >
      <Stack gap={5}>
        <OnboardingProgress currentStepId={currentStepId} />
        <div className="sov-onboarding-step-body">
          <OnboardingStepContent stepId={currentStepId} />
        </div>
      </Stack>
    </Dialog>
  );
}
