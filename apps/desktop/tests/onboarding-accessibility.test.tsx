/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import type { ReactElement } from 'react';
import { OnboardingProgress } from '../src/renderer/onboarding/onboarding-progress.js';
import { ONBOARDING_STEPS } from '../src/renderer/onboarding/onboarding-steps.js';

describe('OnboardingProgress accessibility', () => {
  it('renders an ordered list', () => {
    render(<OnboardingProgress currentStepId="welcome" />);
    const list = document.querySelector('ol');
    expect(list).not.toBeNull();
  });

  it('marks current step with aria-current', () => {
    render(<OnboardingProgress currentStepId="privacy" />);
    const currentStep = document.querySelector('[aria-current="step"]');
    expect(currentStep).not.toBeNull();
  });

  it('renders all five steps', () => {
    render(<OnboardingProgress currentStepId="welcome" />);
    const items = document.querySelectorAll('.sov-onboarding-progress__step');
    expect(items).toHaveLength(ONBOARDING_STEPS.length);
  });

  it('has navigation landmark label', () => {
    render(<OnboardingProgress currentStepId="welcome" />);
    const nav = document.querySelector('nav[aria-label]');
    expect(nav).not.toBeNull();
  });

  it('step numbers are not the only indicator', () => {
    render(<OnboardingProgress currentStepId="privacy" />);
    // Current and completed steps have visually-hidden text
    const hiddenTexts = document.querySelectorAll('.sov-visually-hidden');
    expect(hiddenTexts.length).toBeGreaterThan(0);
  });
});
