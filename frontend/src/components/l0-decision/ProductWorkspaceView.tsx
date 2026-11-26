import { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import { ArrowLeft, CheckCircle2, CloudUpload, Code2, ExternalLink, Play, Rocket, RotateCcw, ShieldCheck } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import { NarrativeStatusCard } from './NarrativeStatusCard';

const CodeDiffDrawer = lazy(() => import('./CodeDiffDrawer'));

interface FactoryStep {
  id: string;
  step_index: number;
  stage: string;
  title: string;
  status: string;
  detail: string;
  output_log: string;
  duration_ms: number;
}

interface FactoryArtifact {
  id: string;
  kind: string;
  path: string;
  summary: string;
}

interface FactoryRunDetail {
  run: {
    id: string;
    title: string;
    intent: string;
    workspace_path: string;
    branch_name: string;
    stage: string;
    status: string;
    spec?: Record<string, unknown>;
    preview_url?: string;
    diff_summary?: string;
    test_summary?: string;
    github_repo?: string;
    hf_space?: string;
  };
  steps: FactoryStep[];
  artifacts: FactoryArtifact[];
  preview_alive: boolean;
  completed?: string[];
  in_progress?: string;
  up_next?: string[];
}

export function ProductWorkspaceView() {
  const { locale, selectedRunId, setRoute } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [detail, setDetail] = useState<FactoryRunDetail | null>(null);
  const [busy, setBusy] = useState(false);
  const [tagName, setTagName] = useState('v0.1.0');
  const [githubRepo, setGithubRepo] = useState('');
  const [hfSpace, setHfSpace] = useState('');
  const [actionMsg, setActionMsg] = useState('');
  const [showCodeDiff, setShowCodeDiff] = useState(false);
  const [deployProvider, setDeployProvider] = useState('cloudflare');
  const [deployProviders, setDeployProviders] = useState<{ id: string; name: string; installed: boolean }[]>([]);
  const [deployUrl, setDeployUrl] = useState('');

  const loadDetail = useCallback(async () => {
    if (!selectedRunId) return;
    try {
      const resp = await fetch(`/api/v4/factory/runs/${encodeURIComponent(selectedRunId)}`);
      if (resp.ok) {
        const data = (await resp.json()) as FactoryRunDetail;
        setDetail(data);
        if (data.run.github_repo) setGithubRepo(data.run.github_repo);
        if (data.run.hf_space) setHfSpace(data.run.hf_space);
      }
    } catch {
      // Ignore offline errors
    }
  }, [selectedRunId]);

  useEffect(() => {
    void loadDetail();
    void fetch('/api/v4/deploy/providers')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { providers?: { id: string; name: string; installed: boolean }[] } | null) => {
        if (d?.providers) setDeployProviders(d.providers);
      })
      .catch(() => {});
  }, [loadDetail]);

  async function deployProduct() {
    if (!selectedRunId) return;
    setBusy(true);
    setActionMsg('');
    try {
      const resp = await fetch(`/api/v4/projects/${encodeURIComponent(selectedRunId)}/deploy`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: deployProvider, dry_run: true }),
      });
      const data = (await resp.json()) as { ok?: boolean; deployment?: { target_url?: string; status?: string }; error?: string };
      if (data.deployment?.target_url) setDeployUrl(data.deployment.target_url);
      setActionMsg(data.ok ? `Deploy (${deployProvider}): ${data.deployment?.status ?? 'ok'}` : data.error || 'Deploy failed');
    } finally {
      setBusy(false);
    }
  }

  async function approveAndBuild() {
    if (!selectedRunId) return;
    setBusy(true);
    setActionMsg('');
    try {
      const resp = await fetch(`/api/v4/factory/runs/${encodeURIComponent(selectedRunId)}/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}',
      });
      const data = await resp.json();
      setActionMsg(data.ok ? 'Build, tests, and live preview succeeded.' : data.error || 'Build failed');
      await loadDetail();
    } finally {
      setBusy(false);
    }
  }

  async function shipProduct() {
    if (!selectedRunId) return;
    setBusy(true);
    try {
      const resp = await fetch(`/api/v4/factory/runs/${encodeURIComponent(selectedRunId)}/ship`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tag_name: tagName,
          github_repo: githubRepo,
          create_github_release: Boolean(githubRepo.includes('/')),
          hf_space: hfSpace,
        }),
      });
      const data = await resp.json();
      setActionMsg(data.ok ? `Shipped ${tagName} & registered maintenance check.` : data.error || 'Ship failed');
      await loadDetail();
    } finally {
      setBusy(false);
    }
  }

  async function undoRun() {
    if (!selectedRunId) return;
    setBusy(true);
    try {
      const resp = await fetch(`/api/v4/factory/runs/${encodeURIComponent(selectedRunId)}/undo`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}',
      });
      const data = await resp.json();
      setActionMsg(data.ok ? 'Rolled back workspace to baseline commit.' : data.error || 'Undo failed');
      await loadDetail();
    } finally {
      setBusy(false);
    }
  }

  if (!selectedRunId || !detail) {
    return (
      <div className="p-6 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3">
        <div className="text-sm text-ink-primary">Select a product from My Products to open its 5-step studio.</div>
        <button
          type="button"
          onClick={() => setRoute('my-products')}
          className="self-start inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
        >
          <ArrowLeft size={14} />
          <span>{t('nav_my_products')}</span>
        </button>
      </div>
    );
  }

  const { run, steps, artifacts } = detail;

  return (
    <div className="flex flex-col gap-5">
      <NarrativeStatusCard
        completed={detail.completed ?? steps.filter((s) => s.status === 'completed').map((s) => s.title || s.stage)}
        inProgress={detail.in_progress ?? `${run.stage} (${run.status})`}
        upNext={detail.up_next ?? []}
      />
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div>
          <button
            type="button"
            onClick={() => setRoute('my-products')}
            className="inline-flex items-center gap-1 text-xs text-ink-muted hover:text-ink-primary mb-1"
          >
            <ArrowLeft size={12} />
            <span>{t('nav_my_products')}</span>
          </button>
          <h1 className="font-display-header text-2xl text-ink-primary">{run.title}</h1>
          <div dir="ltr" className="font-mono text-xs text-ink-muted mt-0.5">
            {run.workspace_path} · branch={run.branch_name} · status={run.status}
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={busy}
            onClick={() => void approveAndBuild()}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded bg-primary text-on-primary text-xs font-medium disabled:opacity-50"
          >
            <Play size={14} />
            <span>{busy ? 'Running Factory...' : 'Approve & Build + Test'}</span>
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => void undoRun()}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary disabled:opacity-50"
          >
            <RotateCcw size={14} />
            <span>Undo</span>
          </button>
          <button
            type="button"
            onClick={() => setShowCodeDiff((v) => !v)}
            className={`inline-flex items-center gap-1.5 px-3 py-2 rounded border text-xs ${
              showCodeDiff
                ? 'bg-primary-soft text-primary border-primary/40'
                : 'bg-surface-2 border-border-subtle text-ink-primary'
            }`}
          >
            <Code2 size={14} />
            <span>{t('code_diff_tab')}</span>
          </button>
        </div>
      </div>

      {showCodeDiff && (
        <Suspense fallback={<div className="p-4 text-xs text-ink-muted">Loading Code & Diff...</div>}>
          <CodeDiffDrawer projectId={run.id} onUndo={() => void undoRun()} />
        </Suspense>
      )}

      {actionMsg && (
        <div className="p-3 rounded-lg bg-surface-2 border border-primary/40 text-xs text-ink-primary font-mono">
          {actionMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Left: Timeline, Spec, Diff & Tests */}
        <div className="lg:col-span-6 flex flex-col gap-4">
          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
            <div className="font-mono text-xs uppercase text-ink-muted">1–3. Build & Self-Heal Timeline</div>
            {steps.map((s) => (
              <div key={s.id} className="p-2.5 rounded bg-surface-1 border border-border-subtle flex flex-col gap-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-medium text-ink-primary inline-flex items-center gap-1.5">
                    <CheckCircle2 size={13} className="text-success" />
                    {s.title}
                  </span>
                  <span dir="ltr" className="font-mono text-[10px] text-ink-muted">
                    {s.stage} · {s.status}
                  </span>
                </div>
                {s.detail && <div className="text-[11px] text-ink-secondary">{s.detail}</div>}
                {s.output_log && (
                  <pre dir="ltr" className="text-[10px] font-mono text-ink-muted overflow-x-auto">
                    {s.output_log}
                  </pre>
                )}
              </div>
            ))}
          </section>

          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
            <div className="font-mono text-xs uppercase text-ink-muted">Generated Artifacts ({artifacts.length})</div>
            {artifacts.map((a) => (
              <div key={a.id} dir="ltr" className="font-mono text-[11px] text-ink-secondary truncate">
                [{a.kind}] {a.path}
              </div>
            ))}
            {run.diff_summary && (
              <pre dir="ltr" className="mt-2 p-2 rounded bg-surface-1 font-mono text-[11px] text-success overflow-x-auto">
                {run.diff_summary}
              </pre>
            )}
          </section>
        </div>

        {/* Right: Live Preview + Launch & Maintain */}
        <div className="lg:col-span-6 flex flex-col gap-4">
          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs uppercase text-ink-muted">3. Live Running Preview</span>
              {run.preview_url && (
                <a
                  href={run.preview_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-mono text-xs text-primary hover:underline"
                >
                  <ExternalLink size={12} />
                  <span>{run.preview_url}</span>
                </a>
              )}
            </div>
            {run.preview_url ? (
              <iframe
                title={`Preview ${run.title}`}
                src={run.preview_url}
                className="w-full h-64 rounded border border-border-subtle bg-surface-1"
              />
            ) : (
              <div className="h-40 rounded border border-border-subtle bg-surface-1 flex items-center justify-center text-xs text-ink-muted">
                Click "Approve & Build + Test" to launch live preview
              </div>
            )}
          </section>

          <section className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3">
            <div className="flex items-center gap-2 font-mono text-xs uppercase text-ink-muted">
              <ShieldCheck size={14} className="text-success" />
              <span>4–5. Launch & Maintain (GitHub + Hugging Face)</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <input
                type="text"
                dir="ltr"
                value={tagName}
                onChange={(e) => setTagName(e.target.value)}
                placeholder="v0.1.0"
                className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <input
                type="text"
                dir="ltr"
                value={githubRepo}
                onChange={(e) => setGithubRepo(e.target.value)}
                placeholder="owner/repo (GitHub Release)"
                className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <input
                type="text"
                dir="ltr"
                value={hfSpace}
                onChange={(e) => setHfSpace(e.target.value)}
                placeholder="hf-space-name (Optional)"
                className="px-3 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              />
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => void shipProduct()}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded bg-success text-on-primary text-xs font-medium disabled:opacity-50"
              >
                <Rocket size={14} />
                <span>Approve & Ship Release</span>
              </button>
              <select
                aria-label={t('deploy_providers_label')}
                value={deployProvider}
                onChange={(e) => setDeployProvider(e.target.value)}
                className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              >
                {(deployProviders.length > 0
                  ? deployProviders
                  : [
                      { id: 'cloudflare', name: 'Cloudflare (wrangler)', installed: false },
                      { id: 'cloud_run', name: 'Google Cloud Run', installed: false },
                      { id: 'kamal', name: 'Kamal', installed: false },
                      { id: 'coolify', name: 'Coolify', installed: false },
                      { id: 'github_releases', name: t('deploy_github_releases'), installed: false },
                    ]
                ).map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
              <button
                type="button"
                disabled={busy}
                onClick={() => void deployProduct()}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded bg-primary text-on-primary text-xs font-medium disabled:opacity-50"
              >
                <CloudUpload size={14} />
                <span>{t('deploy_btn')}</span>
              </button>
              {deployUrl && (
                <a
                  href={deployUrl}
                  target="_blank"
                  rel="noreferrer"
                  dir="ltr"
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-success-bg text-success font-mono text-[11px]"
                >
                  <ExternalLink size={11} />
                  <span>{deployUrl}</span>
                </a>
              )}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
