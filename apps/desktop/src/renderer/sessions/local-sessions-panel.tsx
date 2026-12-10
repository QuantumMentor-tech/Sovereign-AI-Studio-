import { useState, type ReactElement } from 'react';
import { Alert, Button, Card, Stack } from '@sovereign/design-system';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';
import { LocalPersistenceNotice } from './local-persistence-notice.js';
import { SessionProvider, useSessions } from './session-context.js';
import { SessionList } from './session-list.js';
import { SessionEditor } from './session-editor.js';
import { SessionMessageList } from './session-message-list.js';
import { ContextPreviewPanel } from './context-preview-panel.js';
import { SessionComposer } from './session-composer.js';
import { PromptTemplateManager } from './prompt-template-manager.js';
import { GenerationPresetManager } from './generation-preset-manager.js';
import { GenerationProvider, useGeneration } from '../generation/generation-context.js';
import { StreamedResponse } from '../generation/streamed-response.js';

export interface LocalSessionsPanelProps {
  readonly projectId: string;
  readonly defaultModelId?: string;
  readonly defaultProfileId?: string;
}

type SessionViewTab = 'sessions' | 'templates' | 'presets';

function LocalSessionsContent({
  projectId,
  defaultModelId = '',
  defaultProfileId = '',
}: LocalSessionsPanelProps): ReactElement {
  const {
    sessions, selectedSessionId, selectedSession, messages, templates, presets,
    contextPreview, presetCompatibility, draftsBySession, isLoading, isGenerating,
    error, announcement,
    loadAll, selectSession, setDraft, createSession, updateSession,
    archiveSession, restoreSession, loadMessages, previewContext, sendMessage,
    createTemplate, archiveTemplate, restoreTemplate,
    createPreset, archivePreset, restorePreset, checkPresetCompatibility, clearError,
  } = useSessions();
  const {
    activeBySession,
    connectionState,
    announcement: streamAnnouncement,
    startStream,
    cancelGeneration,
    refreshSnapshot,
  } = useGeneration();

  const [activeTab, setActiveTab] = useState<SessionViewTab>('sessions');
  const [search, setSearch] = useState('');
  const [includeArchived, setIncludeArchived] = useState(false);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newTitle, setNewTitle] = useState('Untitled Session');
  const [newModelId, setNewModelId] = useState(defaultModelId);
  const [newProfileId, setNewProfileId] = useState(defaultProfileId);
  const [pendingSwitchId, setPendingSwitchId] = useState<string | null>(null);

  const currentDraft = selectedSessionId ? (draftsBySession[selectedSessionId] ?? '') : '';

  const handleSelectSession = (sessionId: string) => {
    const ok = selectSession(sessionId, false);
    if (!ok) {
      setPendingSwitchId(sessionId);
    } else {
      setPendingSwitchId(null);
    }
  };

  const handleCreateSession = async () => {
    if (!projectId.trim() || !newModelId.trim() || !newProfileId.trim()) return;
    const created = await createSession({
      project_id: projectId.trim(),
      model_id: newModelId.trim(),
      model_profile_id: newProfileId.trim(),
      title: newTitle.trim() || 'Untitled Session',
    });
    if (created) {
      setShowCreateForm(false);
      setNewTitle('Untitled Session');
    }
  };

  const activeStream = selectedSessionId ? activeBySession[selectedSessionId] : undefined;
  const isStreamActive = Boolean(
    activeStream && (
      activeStream.state === 'queued' ||
      activeStream.state === 'preparing' ||
      activeStream.state === 'streaming' ||
      activeStream.state === 'cancelling'
    ),
  );

  return (
    <section aria-labelledby="local-sessions-heading" className="sov-sessions-section" data-testid="local-sessions-section">
      <AccessibilityLiveRegion id="sessions-announcer" message={streamAnnouncement || announcement} />
      <Stack gap={4}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 'var(--sov-space-2)' }}>
          <div id="local-sessions-heading" style={{ fontSize: 'var(--sov-font-size-500)', fontWeight: 600, color: 'var(--sov-color-text-primary)' }}>
            Local Sessions
          </div>
          <div style={{ display: 'flex', gap: 'var(--sov-space-2)', flexWrap: 'wrap' }}>
            <Button variant={activeTab === 'sessions' ? 'primary' : 'ghost'} size="sm" onClick={() => setActiveTab('sessions')}>
              Sessions
            </Button>
            <Button variant={activeTab === 'templates' ? 'primary' : 'ghost'} size="sm" onClick={() => setActiveTab('templates')}>
              Prompt Templates
            </Button>
            <Button variant={activeTab === 'presets' ? 'primary' : 'ghost'} size="sm" onClick={() => setActiveTab('presets')}>
              Generation Presets
            </Button>
            {projectId.trim() && (
              <Button variant="ghost" size="sm" onClick={() => void loadAll(projectId.trim(), { search, includeArchived })} disabled={isLoading}>
                {isLoading ? 'Loading…' : 'Refresh Sessions'}
              </Button>
            )}
          </div>
        </div>

        <LocalPersistenceNotice />

        {error && (
          <Alert intent="warning">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--sov-space-2)' }}>
              <span>{error}</span>
              <Button variant="ghost" size="sm" onClick={clearError}>Dismiss</Button>
            </div>
          </Alert>
        )}

        {pendingSwitchId && (
          <Alert intent="warning">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--sov-space-2)', flexWrap: 'wrap' }}>
              <span>You have an unsaved draft in the current session. Switch anyway? Your draft stays in memory for this session.</span>
              <div style={{ display: 'flex', gap: 'var(--sov-space-2)' }}>
                <Button variant="ghost" size="sm" onClick={() => setPendingSwitchId(null)}>Stay</Button>
                <Button variant="primary" size="sm" onClick={() => { selectSession(pendingSwitchId, true); setPendingSwitchId(null); }}>
                  Switch Session
                </Button>
              </div>
            </div>
          </Alert>
        )}

        {activeTab === 'templates' && (
          <PromptTemplateManager
            projectId={projectId}
            templates={templates}
            onCreate={createTemplate}
            onArchive={archiveTemplate}
            onRestore={restoreTemplate}
          />
        )}

        {activeTab === 'presets' && (
          <GenerationPresetManager
            projectId={projectId}
            presets={presets}
            compatibility={presetCompatibility}
            onCreate={createPreset}
            onArchive={archivePreset}
            onRestore={restorePreset}
            onCheckCompatibility={checkPresetCompatibility}
          />
        )}

        {activeTab === 'sessions' && (
          <div className="sov-sessions-layout">
            <SessionList
              sessions={sessions}
              selectedSessionId={selectedSessionId}
              search={search}
              includeArchived={includeArchived}
              onSearchChange={setSearch}
              onIncludeArchivedChange={setIncludeArchived}
              onSelect={handleSelectSession}
              onCreateClick={() => setShowCreateForm((v) => !v)}
            />

            <Stack gap={3}>
              {showCreateForm && (
                <Card>
                  <Stack gap={2}>
                    <strong>Create Local Session</strong>
                    <div className="sov-session-form-grid">
                      <div className="sov-session-field">
                        <label htmlFor="new-session-title">Title</label>
                        <input id="new-session-title" type="text" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
                      </div>
                      <div className="sov-session-field">
                        <label htmlFor="new-session-model">Model ID</label>
                        <input id="new-session-model" type="text" value={newModelId} onChange={(e) => setNewModelId(e.target.value)} />
                      </div>
                      <div className="sov-session-field">
                        <label htmlFor="new-session-profile">Model Profile ID</label>
                        <input id="new-session-profile" type="text" value={newProfileId} onChange={(e) => setNewProfileId(e.target.value)} />
                      </div>
                    </div>
                    <div style={{ display: 'flex', gap: 'var(--sov-space-2)' }}>
                      <Button variant="primary" size="sm" onClick={() => void handleCreateSession()}>Create Session</Button>
                      <Button variant="ghost" size="sm" onClick={() => setShowCreateForm(false)}>Cancel</Button>
                    </div>
                  </Stack>
                </Card>
              )}

              {!selectedSession ? (
                <Card>
                  <p style={{ margin: 0, color: 'var(--sov-color-text-tertiary)' }}>
                    Select or create a local session to edit settings, preview context, and send prompts.
                  </p>
                </Card>
              ) : (
                <>
                  <SessionEditor
                    session={selectedSession}
                    templates={templates}
                    presets={presets}
                    onSave={async (req) => { await updateSession(selectedSession.session_id, req); }}
                    onArchive={async () => { await archiveSession(selectedSession.session_id, selectedSession.revision); }}
                    onRestore={async () => { await restoreSession(selectedSession.session_id, selectedSession.revision); }}
                  />
                  <ContextPreviewPanel
                    preview={contextPreview}
                    isBusy={isGenerating}
                    onRefreshPreview={() => void previewContext(selectedSession.session_id, { draft_content: currentDraft || null })}
                  />
                  <SessionMessageList
                    messages={messages}
                    includedMessageIds={contextPreview?.included_message_ids}
                    excludedMessageIds={contextPreview?.excluded_message_ids}
                  />
                  {activeStream && activeStream.state !== 'completed' && (
                    <StreamedResponse
                      view={activeStream}
                      connectionState={connectionState}
                      onStop={() => void cancelGeneration(activeStream.generationRunId)}
                      onRefresh={() => {
                        void refreshSnapshot(activeStream.generationRunId);
                        void loadMessages(selectedSession.session_id);
                      }}
                    />
                  )}
                  <SessionComposer
                    draft={currentDraft}
                    isGenerating={isGenerating || isStreamActive}
                    disabled={selectedSession.status === 'archived'}
                    onDraftChange={(val) => setDraft(selectedSession.session_id, val)}
                    onSend={async () => {
                      if (window.sovereign?.generation) {
                        const snap = await startStream(selectedSession.session_id, {
                          content: currentDraft,
                          expected_revision: selectedSession.revision,
                        });
                        if (snap) {
                          setDraft(selectedSession.session_id, '');
                          await loadMessages(selectedSession.session_id);
                        }
                        return;
                      }
                      await sendMessage(selectedSession.session_id, {
                        content: currentDraft,
                        expected_revision: selectedSession.revision,
                      });
                    }}
                  />
                </>
              )}
            </Stack>
          </div>
        )}
      </Stack>
    </section>
  );
}

function LocalSessionsWithGeneration(props: LocalSessionsPanelProps): ReactElement {
  const { loadMessages } = useSessions();
  return (
    <GenerationProvider onGenerationCompleted={(sid) => { void loadMessages(sid); }}>
      <LocalSessionsContent {...props} />
    </GenerationProvider>
  );
}

export function LocalSessionsPanel(props: LocalSessionsPanelProps): ReactElement {
  return (
    <SessionProvider>
      <LocalSessionsWithGeneration {...props} />
    </SessionProvider>
  );
}
