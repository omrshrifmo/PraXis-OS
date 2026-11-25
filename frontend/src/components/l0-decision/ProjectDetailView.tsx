import { useCallback, useEffect, useState } from 'react';
import { ArrowLeft, RotateCcw, Rocket, Save } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface ProjectDetailPayload {
  project: {
    id: string;
    title: string;
    objective: string;
    preset: string;
    autonomy_tier: string;
    status: string;
    provenance_hash?: string;
    slsa_level?: number;
  };
  snapshots: { id: string; label: string; git_ref: string; restored: boolean }[];
}

export function ProjectDetailView({ projectId }: { projectId: string }) {
  const { locale, setSelectedProjectId, setReleaseModalMissionId, refreshCockpit } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [detail, setDetail] = useState<ProjectDetailPayload | null>(null);
  const [title, setTitle] = useState('');
  const [status, setStatus] = useState('');

  const loadDetail = useCallback(async () => {
    const resp = await fetch(`/api/v4/projects/${encodeURIComponent(projectId)}`);
    if (resp.ok) {
      const data = (await resp.json()) as ProjectDetailPayload;
      setDetail(data);
      setTitle(data.project.title || data.project.objective || '');
      setStatus(data.project.status || 'ready_for_build');
    }
  }, [projectId]);

  useEffect(() => {
    void loadDetail();
  }, [loadDetail]);

  async function saveEdits() {
    const resp = await fetch(`/api/v4/projects/${encodeURIComponent(projectId)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, status }),
    });
    if (resp.ok) {
      await loadDetail();
      await refreshCockpit();
    }
  }

  async function rollback(snapshotId: string) {
    const resp = await fetch(`/api/v4/missions/${encodeURIComponent(projectId)}/undo`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ snapshot_id: snapshotId }),
    });
    if (resp.ok) {
      await loadDetail();
      await refreshCockpit();
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('project_detail_heading')}</h1>
          <div className="font-mono text-xs text-ink-muted mt-0.5" dir="ltr">{projectId}</div>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setReleaseModalMissionId(projectId)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-success-bg border border-success/40 text-success text-xs font-medium"
          >
            <Rocket size={14} />
            <span>{t('l0_end_ship_btn')}</span>
          </button>
          <button
            type="button"
            onClick={() => setSelectedProjectId(null)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
          >
            <ArrowLeft size={14} />
            <span>Back</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <h2 className="font-display-header text-lg text-ink-primary">Mission Metadata</h2>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-secondary">Title</span>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-secondary">Status</span>
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs font-mono text-ink-primary"
            >
              <option value="ready_for_build">ready_for_build</option>
              <option value="shipped">shipped</option>
              <option value="rolled_back">rolled_back</option>
            </select>
          </label>
          <button
            type="button"
            onClick={() => void saveEdits()}
            className="self-start inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Save size={13} />
            <span>{t('action_save')}</span>
          </button>
        </section>

        <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3" dir="ltr">
          <h2 className="font-display-header text-lg text-ink-primary">Undo Snapshots</h2>
          {(detail?.snapshots ?? []).length === 0 ? (
            <p className="text-xs text-ink-muted">No snapshots created for this mission yet.</p>
          ) : (
            <div className="flex flex-col gap-2">
              {detail?.snapshots.map((s) => (
                <div key={s.id} className="p-2.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between gap-2 text-xs">
                  <div>
                    <div className="font-mono text-ink-primary">{s.label || s.id}</div>
                    <div className="font-mono text-[11px] text-ink-muted">ref: {s.git_ref} · {s.restored ? 'RESTORED' : 'READY'}</div>
                  </div>
                  <button
                    type="button"
                    onClick={() => void rollback(s.id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-surface-3 text-ink-primary hover:text-warning"
                  >
                    <RotateCcw size={12} />
                    <span>Restore</span>
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
