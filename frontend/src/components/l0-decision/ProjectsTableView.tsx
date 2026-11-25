import { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, Eye, Plus, Rocket, Search, Trash2 } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore, type MissionRecord } from '../../store/useCockpitStore';

export function ProjectsTableView() {
  const { locale, setRoute, setSelectedProjectId, setReleaseModalMissionId, refreshCockpit } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [projects, setProjects] = useState<MissionRecord[]>([]);
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');

  const loadProjects = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/projects');
      if (resp.ok) {
        const data = (await resp.json()) as { projects?: MissionRecord[] };
        setProjects(data.projects ?? []);
      }
    } catch {
      // Offline fallback
    }
  }, []);

  useEffect(() => {
    void loadProjects();
  }, [loadProjects]);

  async function deleteProject(id: string) {
    const resp = await fetch(`/api/v4/projects/${encodeURIComponent(id)}`, { method: 'DELETE' });
    if (resp.ok) {
      await loadProjects();
      await refreshCockpit();
    }
  }

  const filtered = projects.filter((p) => {
    if (statusFilter !== 'all' && p.status !== statusFilter) return false;
    if (!query.trim()) return true;
    const q = query.trim().toLowerCase();
    return (
      p.title.toLowerCase().includes(q) ||
      p.objective.toLowerCase().includes(q) ||
      p.preset.toLowerCase().includes(q)
    );
  });

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('projects_heading')}</h1>
          <p className="text-xs text-ink-secondary mt-1">{filtered.length} active records in SQLite WAL</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="relative flex items-center">
            <Search size={14} className="absolute start-3 text-ink-muted pointer-events-none" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter projects..."
              className="ps-8 pe-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary focus:outline-none focus:border-primary"
            />
          </div>
          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs font-mono text-ink-primary"
          >
            <option value="all">ALL</option>
            <option value="ready_for_build">READY</option>
            <option value="shipped">SHIPPED</option>
            <option value="rolled_back">ROLLED_BACK</option>
          </select>
          <button
            type="button"
            onClick={() => {
              setSelectedProjectId('__new__');
              setRoute('projects');
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Plus size={14} />
            <span>{t('projects_new_btn')}</span>
          </button>
        </div>
      </div>

      <div className="bg-surface-2 border border-border-subtle rounded-lg overflow-x-auto" dir="ltr">
        <table className="w-full text-xs">
          <thead className="bg-surface-1 border-b border-border-subtle font-mono text-[11px] text-ink-muted">
            <tr>
              <th className="text-start px-4 py-2.5">MISSION</th>
              <th className="text-start px-4 py-2.5">PRESET</th>
              <th className="text-start px-4 py-2.5">AUTONOMY</th>
              <th className="text-start px-4 py-2.5">STATUS</th>
              <th className="text-start px-4 py-2.5">ATTESTATION</th>
              <th className="text-end px-4 py-2.5">ACTIONS</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border-subtle">
            {filtered.map((m) => (
              <tr key={m.id} className="hover:bg-surface-3/40">
                <td className="px-4 py-2.5 font-medium text-ink-primary max-w-xs truncate">{m.title || m.objective}</td>
                <td className="px-4 py-2.5 font-mono text-ink-secondary">{m.preset}</td>
                <td className="px-4 py-2.5 font-mono text-ink-muted">{m.autonomy_tier}</td>
                <td className="px-4 py-2.5">
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-primary-soft text-primary font-mono text-[10px]">
                    <CheckCircle2 size={11} />
                    {m.status}
                  </span>
                </td>
                <td className="px-4 py-2.5 font-mono text-ink-muted">SLSA-{m.slsa_level || 3}</td>
                <td className="px-4 py-2.5 text-end">
                  <div className="inline-flex items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => setSelectedProjectId(m.id)}
                      className="inline-flex items-center gap-1 px-2 py-1 rounded bg-surface-3 text-ink-primary hover:text-primary"
                    >
                      <Eye size={12} />
                      <span>Inspect</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setReleaseModalMissionId(m.id)}
                      className="inline-flex items-center gap-1 px-2 py-1 rounded bg-success-bg text-success"
                    >
                      <Rocket size={12} />
                      <span>Release</span>
                    </button>
                    <button
                      type="button"
                      aria-label={`Delete ${m.id}`}
                      onClick={() => void deleteProject(m.id)}
                      className="p-1 rounded bg-danger-bg text-danger"
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
