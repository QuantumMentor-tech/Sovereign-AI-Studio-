/**
 * Model quantization and profile renderer workflows — Step 34.
 * @vitest-environment jsdom
 */
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { ModelQuantizationPanel } from '../src/renderer/registry/model-quantization-panel.js';
import { ModelProfilesPanel } from '../src/renderer/registry/model-profiles-panel.js';
import { RegistryDetail } from '../src/renderer/registry/registry-detail.js';
import type { ModelFamily, ModelProfile, ModelVariant } from '../src/shared/model-profile-contracts.js';

const variant: ModelVariant = {
  variant_id: 'variant-1', family_id: null, model_id: 'model-1', quantization: 'Q4_K_M',
  quantization_original_label: 'q4-k-m custom', quantization_confidence: 'reported',
  runtime_compatibility: ['llama-cpp'], revision: 1,
  created_at: '2026-08-12T00:00:00Z', updated_at: '2026-08-12T00:00:00Z',
};

const family: ModelFamily = {
  family_id: 'family-1', project_id: 'project-1', name: 'Example Family', description: null,
  architecture_hint: null, parameter_count: null, revision: 1,
  created_at: '2026-08-12T00:00:00Z', updated_at: '2026-08-12T00:00:00Z',
};

const profile: ModelProfile = {
  profile_id: 'profile-1', model_id: 'model-1', name: 'Balanced', description: 'Local balanced settings',
  runtime_adapter_id: 'llama-cpp', compute_mode: 'automatic', context_size: 4096, cpu_threads: 8,
  batch_size: 512, gpu_offload_layers: 0, memory_map_enabled: true, memory_lock_enabled: false,
  execution_timeout_seconds: 120, status: 'active', is_default: false, revision: 1,
  created_at: '2026-08-12T00:00:00Z', updated_at: '2026-08-12T00:00:00Z', archived_at: null,
};

function makeBridge() {
  return {
    list: vi.fn().mockResolvedValue([profile]),
    create: vi.fn().mockResolvedValue(profile),
    get: vi.fn().mockResolvedValue(profile),
    update: vi.fn().mockResolvedValue(profile),
    duplicate: vi.fn().mockResolvedValue({ ...profile, profile_id: 'profile-2', name: 'Balanced copy' }),
    archive: vi.fn().mockResolvedValue({ profile_id: 'profile-1', status: 'archived' }),
    restore: vi.fn().mockResolvedValue({ profile_id: 'profile-1', status: 'active' }),
    setDefault: vi.fn().mockResolvedValue({ profile_id: 'profile-1', is_default: true }),
    getCompatibility: vi.fn().mockResolvedValue({ profile_id: 'profile-1', model_id: 'model-1', compatibility_state: 'compatible', warnings: [], reasons: [] }),
    recommend: vi.fn().mockResolvedValue({
      recommendation_id: 'recommendation-1', model_id: 'model-1', resource_tier: 'local',
      suggested_compute_mode: 'cpu', suggested_context_size: 8192, suggested_cpu_threads: 6,
      suggested_batch_size: 256, suggested_gpu_offload_layers: 0, memory_map_recommended: true,
      warnings: [], reasons: ['Based on available local resources.'], confidence: 'medium', expires_at: '2026-08-12T01:00:00Z',
    }),
    test: vi.fn().mockResolvedValue({ job_id: 'job-1', profile_id: 'profile-1', status: 'queued' }),
    getVariant: vi.fn().mockResolvedValue(variant),
    updateVariant: vi.fn().mockResolvedValue({ ...variant, quantization_original_label: 'My Exact Label' }),
    listFamilies: vi.fn().mockResolvedValue([family]),
    createFamily: vi.fn().mockResolvedValue({ ...family, family_id: 'family-2', name: 'New Family' }),
    getFamily: vi.fn().mockResolvedValue(family),
    updateFamily: vi.fn().mockResolvedValue(family),
    assignVariant: vi.fn().mockResolvedValue({ model_id: 'model-1', family_id: 'family-1' }),
    getMemoryEstimate: vi.fn().mockResolvedValue({ model_id: 'model-1', estimated_minimum_bytes: 4 * 1024 ** 3, estimated_recommended_bytes: 6 * 1024 ** 3, confidence: 'medium', assumptions: [] }),
  };
}

let bridge: ReturnType<typeof makeBridge>;

beforeEach(() => {
  bridge = makeBridge();
  Object.defineProperty(window.sovereign, 'modelProfiles', { configurable: true, value: bridge });
});

describe('ModelQuantizationPanel', () => {
  it('loads provenance and saves the exact reported label with a family', async () => {
    render(<ModelQuantizationPanel modelId="model-1" projectId="project-1" />);
    expect(await screen.findByDisplayValue('q4-k-m custom')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText(/quantization label/i), { target: { value: 'My Exact Label' } });
    fireEvent.change(screen.getByLabelText('Model family'), { target: { value: 'family-1' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save Metadata' }));
    await waitFor(() => expect(bridge.updateVariant).toHaveBeenCalledWith('model-1', { quantization: 'My Exact Label', family_id: 'family-1' }));
    expect(await screen.findByText('Quantization metadata saved.')).toBeInTheDocument();
  });

  it('creates a project-scoped family without exposing paths', async () => {
    const { container } = render(<ModelQuantizationPanel modelId="model-1" projectId="project-1" />);
    await screen.findByText(/stored value/i);
    fireEvent.change(screen.getByLabelText('New family name'), { target: { value: 'New Family' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create Family' }));
    await waitFor(() => expect(bridge.createFamily).toHaveBeenCalledWith({ project_id: 'project-1', name: 'New Family' }));
    expect(container.textContent).not.toMatch(/source_path|absolute_path|executable_path/i);
  });
});

describe('ModelProfilesPanel', () => {
  it('creates a bounded profile without prompt or path fields', async () => {
    render(<ModelProfilesPanel modelId="model-1" />);
    await screen.findByText('Balanced');
    fireEvent.change(screen.getByLabelText(/profile name/i), { target: { value: 'CPU Profile' } });
    fireEvent.click(screen.getByRole('button', { name: 'Create Profile' }));
    await waitFor(() => expect(bridge.create).toHaveBeenCalled());
    const request = bridge.create.mock.calls[0]?.[1] as Record<string, unknown>;
    expect(request['name']).toBe('CPU Profile');
    expect(request).not.toHaveProperty('prompt');
    expect(request).not.toHaveProperty('source_path');
    expect(request).not.toHaveProperty('executable_path');
  });

  it('blocks testing until a compatible result is known', async () => {
    render(<ModelProfilesPanel modelId="model-1" />);
    const testButton = await screen.findByRole('button', { name: 'Test' });
    expect(testButton).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Check Compatibility' }));
    await waitFor(() => expect(testButton).toBeEnabled());
    fireEvent.click(testButton);
    await waitFor(() => expect(bridge.test).toHaveBeenCalledWith('profile-1'));
    expect(await screen.findByText('Profile test queued.')).toBeInTheDocument();
  });

  it('supports duplicate, default, and archive operations', async () => {
    render(<ModelProfilesPanel modelId="model-1" />);
    await screen.findByText('Balanced');
    fireEvent.click(screen.getByRole('button', { name: 'Duplicate' }));
    await waitFor(() => expect(bridge.duplicate).toHaveBeenCalledWith('profile-1', 'Balanced copy'));
    fireEvent.click(screen.getByRole('button', { name: 'Set Default' }));
    await waitFor(() => expect(bridge.setDefault).toHaveBeenCalledWith('profile-1', 1));
    fireEvent.click(screen.getByRole('button', { name: 'Archive' }));
    await waitFor(() => expect(bridge.archive).toHaveBeenCalledWith('profile-1'));
  });

  it('requires explicit approval before applying recommendation values', async () => {
    render(<ModelProfilesPanel modelId="model-1" />);
    await screen.findByText('Balanced');
    expect(screen.getByLabelText('Context size')).toHaveValue(4096);
    fireEvent.click(screen.getByRole('button', { name: 'Recommend' }));
    const applyButton = await screen.findByRole('button', { name: 'Use Recommendation' });
    expect(screen.getByLabelText('Context size')).toHaveValue(4096);
    fireEvent.click(applyButton);
    expect(screen.getByLabelText('Context size')).toHaveValue(8192);
    expect(screen.getByLabelText('Compute mode')).toHaveValue('cpu');
  });

  it('shows an advisory memory estimate', async () => {
    render(<ModelProfilesPanel modelId="model-1" />);
    await screen.findByText('Balanced');
    fireEvent.click(screen.getByRole('button', { name: 'Estimate Memory' }));
    expect(await screen.findByText(/minimum:/i)).toHaveTextContent('4.00 GiB');
    expect(bridge.getMemoryEstimate).toHaveBeenCalledWith('model-1', 4096);
  });
});

describe('RegistryDetail model-only panels', () => {
  it('does not mount model profile panels for datasets', () => {
    render(<RegistryDetail kind="dataset" item={{ dataset_id: 'dataset-1', name: 'Data', availability_state: 'available', status: 'active', source_name: null, size_bytes: null, source_mode: 'metadata-only', project_id: 'project-1', revision: 1 }} />);
    expect(screen.queryByRole('heading', { name: 'Quantization' })).not.toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: 'Profiles' })).not.toBeInTheDocument();
    expect(bridge.getVariant).not.toHaveBeenCalled();
  });
});