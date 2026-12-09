/**
 * Registry page — Step 28.
 * Models, Datasets, Artifacts tabs. Project-scoped.
 * No file paths in UI. No model execution. No content parsing.
 */
import { useState, useCallback, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import { RegistryProvider, useRegistry } from './registry-context.js';
import { RegistryTabs } from './registry-tabs.js';
import { RegistryList } from './registry-list.js';
import { RegistryDetail } from './registry-detail.js';
import { RegistryForm } from './registry-form.js';
import { LocalSessionsPanel } from '../sessions/local-sessions-panel.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import type { RegistryEntityKind } from '../../shared/registry-contracts.js';

function RegistryContent(): ReactElement {
  const { items, activeKind, isLoading, error, setKind, reload } = useRegistry();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [projectId, setProjectId] = useState('');
  const [announcement, setAnnouncement] = useState('');

  const idKey = activeKind === 'model' ? 'model_id' : activeKind === 'dataset' ? 'dataset_id' : 'artifact_id';
  const selectedItem = items.find(i => (i as any)[idKey] === selectedId) as Record<string, unknown> | undefined ?? null;

  const handleLoad = useCallback(() => {
    if (!projectId.trim()) return;
    reload({ project_id: projectId.trim(), status: 'active', limit: 50 });
  }, [projectId, reload]);

  const handleTabChange = useCallback((kind: RegistryEntityKind) => {
    setKind(kind);
    setSelectedId(null);
    setShowForm(false);
    if (projectId) reload({ project_id: projectId, status: 'active', limit: 50 });
  }, [setKind, projectId, reload]);

  return (
    <section aria-labelledby="registry-heading" data-sov-page="models">
      <AccessibilityLiveRegion id="registry-announcer" message={announcement} />
      <h2 id="registry-heading" style={{ fontSize: 'var(--sov-font-size-600)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)', margin: '0 0 var(--sov-space-4)' }}>
        Model, Dataset, and Artifact Registry
      </h2>

      <Alert intent="info" style={{ marginBottom: 'var(--sov-space-4)' }}>
        This registry stores metadata only. Files are not copied, executed, or parsed.
      </Alert>

      <div style={{ display: 'flex', gap: 'var(--sov-space-3)', alignItems: 'flex-end', marginBottom: 'var(--sov-space-4)', flexWrap: 'wrap' }}>
        <div>
          <label htmlFor="registry-project-id" style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
            Project ID
          </label>
          <input
            id="registry-project-id"
            type="text"
            value={projectId}
            onChange={e => setProjectId(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleLoad()}
            placeholder="Enter project ID"
            style={{ padding: 'var(--sov-space-2) var(--sov-space-3)', background: 'var(--sov-color-surface-raised)', border: '1px solid var(--sov-color-border-default)', borderRadius: 'var(--sov-radius-sm)', color: 'var(--sov-color-text-primary)', fontSize: 'var(--sov-font-size-200)' }}
          />
        </div>
        <Button variant="ghost" size="sm" onClick={handleLoad}>Load</Button>
      </div>

      <RegistryTabs activeKind={activeKind} onSelect={handleTabChange} />

      <div role="tabpanel" id={`registry-panel-${activeKind}`} aria-labelledby={`registry-tab-${activeKind}`}>
        <Stack gap={4}>
          {error && <Alert intent="warning">{error}</Alert>}

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
              {isLoading ? 'Loading…' : `${items.length} records`}
            </span>
            {projectId && (
              <Button variant="ghost" size="sm" onClick={() => setShowForm(!showForm)}>
                {showForm ? 'Cancel' : `+ Register ${activeKind}`}
              </Button>
            )}
          </div>

          {showForm && projectId && (
            <RegistryForm
              kind={activeKind}
              projectId={projectId}
              onCreated={() => {
                setShowForm(false);
                setAnnouncement(`${activeKind} registered.`);
                handleLoad();
              }}
              onCancel={() => setShowForm(false)}
            />
          )}

          <RegistryList
            kind={activeKind}
            items={items as Record<string, unknown>[]}
            selectedId={selectedId}
            onSelect={setSelectedId}
          />

          {selectedItem && (
            <RegistryDetail
              kind={activeKind}
              item={selectedItem}
              onRefreshed={() => { setAnnouncement('Availability refreshed.'); handleLoad(); }}
              onArchived={() => { setSelectedId(null); setAnnouncement(`${activeKind} archived.`); handleLoad(); }}
            />
          )}
        </Stack>
      </div>

      <LocalSessionsPanel
        projectId={projectId}
        defaultModelId={activeKind === 'model' && selectedId ? selectedId : ''}
      />
    </section>
  );
}

export function RegistryPage(): ReactElement {
  return (
    <RegistryProvider>
      <RegistryContent />
    </RegistryProvider>
  );
}
