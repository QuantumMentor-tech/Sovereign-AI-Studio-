import React, { useState } from 'react';
import { Button } from '@sovereign/design-system';
import type { PlanStepAddRequest, StepKind } from '../../shared/plan-contracts.js';

export interface PlanStepEditorProps {
  disabled: boolean;
  onAddStep: (req: PlanStepAddRequest) => void;
}

export function PlanStepEditor({ disabled, onAddStep }: PlanStepEditorProps): React.JSX.Element {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [stepKind, setStepKind] = useState<StepKind>('analysis');

  const handleSubmit = () => {
    if (!title.trim()) return;
    onAddStep({
      title: title.trim(),
      description: description.trim(),
      step_kind: stepKind,
    });
    setTitle('');
    setDescription('');
  };

  return (
    <div aria-label="Add Plan Step" style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
      <input
        type="text"
        aria-label="New step title"
        placeholder="Step title"
        value={title}
        disabled={disabled}
        onChange={(e) => setTitle(e.target.value)}
      />
      <input
        type="text"
        aria-label="New step description"
        placeholder="Description"
        value={description}
        disabled={disabled}
        onChange={(e) => setDescription(e.target.value)}
      />
      <select
        aria-label="Step kind"
        value={stepKind}
        disabled={disabled}
        onChange={(e) => setStepKind(e.target.value as StepKind)}
      >
        <option value="analysis">analysis</option>
        <option value="information-gathering">information-gathering</option>
        <option value="content-generation">content-generation</option>
        <option value="code-generation">code-generation</option>
        <option value="validation">validation</option>
        <option value="human-review">human-review</option>
      </select>
      <Button variant="secondary" size="sm" disabled={disabled || !title.trim()} onClick={handleSubmit}>
        Add Step
      </Button>
    </div>
  );
}
