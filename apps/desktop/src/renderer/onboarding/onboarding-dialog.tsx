/**
 * OnboardingDialog — five-step guided setup dialog.
 *
 * Focus hardening (Step 18):
 * - When a step changes, focus moves to the step heading.
 * - When the dialog closes, focus is restored to the trigger element.
 * - Escape key closes the dialog without trapping focus.
 * - Dialog has correct aria-labelledby and aria-describedby.
 */
import { useEffect, useRef, type ReactElement } from 'react';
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

  // Ref to the step heading so we can move focus there on step change
  const stepHeadingRef = useRef<HTMLHeadingElement>(null);
  // Track the previous step to detect actual step changes
  const prevStepId = useRef(currentStepId);

  // Move focus to the step heading when the step changes within an open dialog
  useEffect(() => {
    if (!isOpen) return;
    if (currentStepId === prevStepId.current) return;
    prevStepId.current = currentStepId;
    // Use rAF to allow DOM to update before focusing
    const frame = requestAnimationFrame(() => {
      stepHeadingRef.current?.focus();
    });
    return () => cancelAnimationFrame(frame);
  }, [currentStepId, isOpen]);

  // Reset prev step tracking when dialog opens
  useEffect(() => {
    if (isOpen) {
      prevStepId.current = currentStepId;
    }
  }, [isOpen, currentStepId]);

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(open) => { if (!open) closeOnboarding(); }}
      title={currentStep?.title ?? 'Getting Started'}
      {...(currentStep?.description !== undefined
        ? { description: currentStep.description }
        : {})}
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
        {/* Step heading — focus target for step changes */}
        <h3
          ref={stepHeadingRef}
          tabIndex={-1}
          data-sov-dialog="onboarding"
          style={{
            fontSize: 'var(--sov-font-size-400)',
            fontWeight: 'var(--sov-font-weight-semibold)',
            color: 'var(--sov-color-text-primary)',
            margin: 0,
            outline: 'none',
          }}
        >
          {currentStep?.title ?? 'Getting Started'}
        </h3>
        <div className="sov-onboarding-step-body">
          <OnboardingStepContent stepId={currentStepId} />
        </div>
      </Stack>
    </Dialog>
  );
}
