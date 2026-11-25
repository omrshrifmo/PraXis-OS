import { useCallback, useEffect, useState } from 'react';
import { Cpu, ExternalLink, FolderGit2, Layers, Plus, Rocket, Trash2 } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface FactoryRun {
  id: string;
  title: string;
  intent: string;
  stage: string;
  status: string;
  workspace_path: string;
  branch_name: string;
  preview_url?: string;
  github_repo?: string;
  hf_space?: string;
  test_summary?: string;
  org_id?: string | null;
  brand_id?: string | null;
}

interface PortfolioRef {
  organizations?: { id: string; name: string }[];
  brands?: { id: string; org_id: string; name: string; primary_color?: string }[];
}

interface SystemProfile {
  active_profile: string;
  spec: { label: string; daemon_ram_target_mb: number; max_parallel_workers: number };
  hardware: { cpu_cores: number; ram_total_gb: number; gpu?: { has_gpu: boolean; name: string } };
}

const STAGES = ['plan', 'build', 'preview', 'ship', 'maintain'] as const;

export function MyProductsHomeView() {
  const { locale, activeOrgId, activeBrandId, setRoute, setSelectedRunId } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [runs, setRuns] = useState<FactoryRun[]>([]);
  const [orgs, setOrgs] = useState<{ id: string; name: string }[]>([]);
  const [brands, setBrands] = useState<{ id: string; org_id: string; name: string; primary_color?: string }[]>([]);
  const [profile, setProfile] = useState<SystemProfile | null>(null);
  const [showNew, setShowNew] = useState(false);
  const [title, setTitle] = useState('');
  const [intent, setIntent] = useState('');
  const [repoUrl, setRepoUrl] = useState('');
  const [stackHint, setStackHint] = useState('python-web');
  const [newOrgId, setNewOrgId] = useState(activeOrgId ?? '');
  const [newBrandId, setNewBrandId] = useState(activeBrandId ?? '');
  const [creating, setCreating] = useState(false);

  const loadAll = useCallback(async () => {
    try {
      const qs = new URLSearchParams();
      if (activeOrgId) qs.set('org_id', activeOrgId);
      if (activeBrandId) qs.set('brand_id', activeBrandId);
      const runsUrl = qs.toString() ? `/api/v4/factory/runs?${qs.toString()}` : '/api/v4/factory/runs';
      const [rResp, pResp, tResp] = await Promise.all([
        fetch(runsUrl),
        fetch('/api/v4/system/profile'),
        fetch('/api/v4/portfolio/tree'),
      ]);
      if (rResp.ok) {
        const d = (await rResp.json()) as { runs?: FactoryRun[] };
        setRuns(d.runs ?? []);
      }
      if (pResp.ok) {
        const p = (await pResp.json()) as SystemProfile;
        if (p?.active_profile && p?.hardware && p?.spec) setProfile(p);
      }
      if (tResp.ok) {
        const td = (await tResp.json()) as PortfolioRef;
        setOrgs(td.organizations ?? []);
        setBrands(td.brands ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, [activeOrgId, activeBrandId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  async function createProduct(e: React.FormEvent) {
    e.preventDefault();
    if (!intent.trim()) return;
    setCreating(true);
    try {
      const resp = await fetch('/api/v4/factory/runs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: title.trim() || intent.trim().slice(0, 42),
          intent: intent.trim(),
          repo_url: repoUrl.trim(),
          stack_hint: stackHint,
          org_id: (newOrgId || activeOrgId) ?? '',
          brand_id: (newBrandId || activeBrandId) ?? '',
        }),
      });
      if (resp.ok) {
        const data = (await resp.json()) as { run?: FactoryRun };
        setTitle('');
        setIntent('');
        setRepoUrl('');
        setShowNew(false);
        await loadAll();
        if (data.run?.id) {
          setSelectedRunId(data.run.id);
          setRoute('product-workspace');
        }
      }
    } finally {
      setCreating(false);
    }
  }

  async function deleteRun(id: string) {
    await fetch(`/api/v4/factory/runs/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadAll();
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('products_home_heading')}</h1>
          <p className="text-xs text-ink-secondary mt-1">{t('products_home_subtitle')}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {profile && (
            <span
              dir="ltr"
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded bg-surface-2 border border-border-subtle font-mono text-[11px] text-ink-secondary"
            >
              <Cpu size={13} className="text-primary" />
              <span>
                {profile.active_profile.toUpperCase()} · {profile.hardware.ram_total_gb} GB RAM ·{' '}
                {profile.spec.max_parallel_workers} workers
              </span>
            </span>
          )}
          <button
            type="button"
            onClick={() => setShowNew((v) => !v)}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Plus size={14} />
            <span>{t('products_new_btn')}</span>
          </button>
        </div>
      </div>

      {showNew && (
        <form
          onSubmit={(e) => void createProduct(e)}
          className="bg-surface-2 border border-primary/40 rounded-lg p-4 flex flex-col gap-3"
        >
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Product name (e.g. InvoiceFlow API)"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <select
              value={stackHint}
              onChange={(e) => setStackHint(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            >
              <option value="python-web">Python Web / API Service</option>
              <option value="static-web">Static Web / Landing Page</option>
              <option value="node-web">Node.js / TypeScript App</option>
              <option value="rust-cli">Rust CLI / Systems Tool</option>
            </select>
            <input
              type="text"
              dir="ltr"
              value={repoUrl}
              onChange={(e) => setRepoUrl(e.target.value)}
              placeholder="Optional GitHub repo (owner/repo or URL)"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
          </div>
          {(orgs.length > 0 || brands.length > 0) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <select
                value={newOrgId}
                onChange={(e) => setNewOrgId(e.target.value)}
                className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              >
                <option value="">{t('portfolio_all_companies')}</option>
                {orgs.map((o) => (
                  <option key={o.id} value={o.id}>
                    {o.name}
                  </option>
                ))}
              </select>
              <select
                value={newBrandId}
                onChange={(e) => setNewBrandId(e.target.value)}
                className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              >
                <option value="">{t('portfolio_all_brands')}</option>
                {brands.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.name}
                  </option>
                ))}
              </select>
            </div>
          )}
          <textarea
            rows={3}
            value={intent}
            onChange={(e) => setIntent(e.target.value)}
            placeholder="Describe what your product should do in plain language..."
            className="p-3 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
          <div className="flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setShowNew(false)}
              className="px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-secondary"
            >
              {t('action_cancel')}
            </button>
            <button
              type="submit"
              disabled={creating}
              className="inline-flex items-center gap-1.5 px-4 py-1.5 rounded bg-success text-on-primary text-xs font-medium disabled:opacity-50"
            >
              <Rocket size={13} />
              <span>{creating ? 'Creating Plan...' : 'Create Plan & Open Studio'}</span>
            </button>
          </div>
        </form>
      )}

      {runs.length === 0 ? (
        <div className="p-8 rounded-lg bg-surface-2 border border-border-subtle text-center flex flex-col items-center gap-3">
          <Layers size={28} className="text-primary" />
          <div className="text-sm font-medium text-ink-primary">No products yet</div>
          <p className="text-xs text-ink-secondary max-w-md">
            Start your first real software product. PraXis creates an isolated workspace, writes and tests real code,
            serves a live preview, and ships directly to GitHub or Hugging Face.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {runs.map((run) => {
            const stageIdx = Math.max(0, STAGES.indexOf((run.stage as (typeof STAGES)[number]) || 'plan'));
            return (
              <article
                key={run.id}
                className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3 hover:border-primary/40 transition-colors"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h2 className="font-medium text-base text-ink-primary">{run.title}</h2>
                    <div dir="ltr" className="font-mono text-[11px] text-ink-muted mt-0.5">
                      {run.branch_name} · {run.status}
                    </div>
                    {(run.org_id || run.brand_id) && (
                      <div className="flex flex-wrap gap-1.5 mt-1">
                        {run.org_id && (
                          <span className="px-1.5 py-0.5 rounded bg-surface-3 text-[10px] font-mono text-ink-secondary">
                            {orgs.find((o) => o.id === run.org_id)?.name ?? run.org_id}
                          </span>
                        )}
                        {run.brand_id && (
                          <span className="px-1.5 py-0.5 rounded bg-primary-soft text-[10px] font-mono text-primary">
                            {brands.find((b) => b.id === run.brand_id)?.name ?? run.brand_id}
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                  <button
                    type="button"
                    aria-label={`Delete ${run.title}`}
                    onClick={() => void deleteRun(run.id)}
                    className="p-1 text-ink-muted hover:text-danger"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>

                <p className="text-xs text-ink-secondary line-clamp-2">{run.intent}</p>

                <div className="flex items-center gap-1" dir="ltr">
                  {STAGES.map((st, idx) => (
                    <span
                      key={st}
                      className={`flex-1 text-center py-0.5 rounded font-mono text-[10px] uppercase ${
                        idx <= stageIdx ? 'bg-primary-soft text-primary' : 'bg-surface-3 text-ink-muted'
                      }`}
                    >
                      {st}
                    </span>
                  ))}
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-border-subtle">
                  <div className="flex items-center gap-2 font-mono text-[11px] text-ink-muted" dir="ltr">
                    {run.github_repo && (
                      <span className="inline-flex items-center gap-1">
                        <FolderGit2 size={12} />
                        {run.github_repo}
                      </span>
                    )}
                    {run.preview_url && (
                      <a
                        href={run.preview_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-success hover:underline"
                      >
                        <ExternalLink size={11} />
                        Preview
                      </a>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedRunId(run.id);
                      setRoute('product-workspace');
                    }}
                    className="px-3 py-1 rounded bg-primary text-on-primary text-xs font-medium"
                  >
                    Open Studio
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
