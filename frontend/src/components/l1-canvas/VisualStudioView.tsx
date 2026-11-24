import { Component, type ReactNode, lazy, Suspense, useState } from 'react';
import { CheckCircle2, Sparkles } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

const WireframeIsland = lazy(() => import('./WireframeIsland'));

class CanvasBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed) {
      return (
        <div className="h-[380px] flex items-center justify-center bg-surface-1 border border-border-subtle rounded text-xs text-ink-muted">
          Excalidraw SVG canvas fallback active
        </div>
      );
    }
    return this.props.children;
  }
}

export function VisualStudioView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [missionTitle, setMissionTitle] = useState('Inventory Checkout Flow');
  const [nodes, setNodes] = useState<string[]>(['Start Gate Header', 'Order Split Panel', 'Orders Table']);
  const [compiledSpec, setCompiledSpec] = useState<string>('');
  const [busy, setBusy] = useState(false);

  async function handleCompile() {
    setBusy(true);
    try {
      const resp = await fetch('/api/v4/studio/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mission_title: missionTitle,
          canvas: {
            nodes: nodes.map((label, idx) => ({
              id: `node_${idx + 1}`,
              label,
              kind: label.toLowerCase().includes('table') ? 'entity' : 'screen',
            })),
            edges: nodes.length > 1 ? [{ source: 'node_1', target: 'node_2' }] : [],
          },
        }),
      });
      if (resp.ok) {
        const data = (await resp.json()) as { spec_md?: string };
        setCompiledSpec(data.spec_md ?? '');
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <h1 className="font-display-header text-2xl text-ink-primary">{t('l1_studio_heading')}</h1>
        <div className="flex items-center gap-2">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-success-bg text-success text-xs font-mono">
            <CheckCircle2 size={14} />
            <span>{t('l1_studio_wcag_badge')}</span>
          </span>
          <button
            type="button"
            disabled={busy}
            onClick={() => void handleCompile()}
            className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-primary text-on-primary text-xs font-medium disabled:opacity-50"
          >
            <Sparkles size={14} />
            <span>{t('l1_studio_compile_btn')}</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-8 flex flex-col gap-3">
          <input
            type="text"
            value={missionTitle}
            onChange={(e) => setMissionTitle(e.target.value)}
            className="px-3 py-2 rounded bg-surface-2 border border-border-subtle text-sm text-ink-primary"
          />
          <CanvasBoundary>
            <Suspense fallback={<div className="h-[380px] flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
              <WireframeIsland onElementsChange={(labels) => setNodes(labels)} />
            </Suspense>
          </CanvasBoundary>
        </div>

        <div className="xl:col-span-4 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="text-xs font-mono uppercase text-ink-muted">SpecKit Output</div>
          <pre
            dir="ltr"
            className="flex-1 min-h-[340px] max-h-[380px] overflow-auto bg-surface-1 border border-border-subtle rounded p-3 font-mono text-xs text-ink-secondary whitespace-pre-wrap"
          >
            {compiledSpec || `# ${missionTitle}\n${nodes.map((n, i) => `FR-00${i + 1}: ${n}`).join('\n')}`}
          </pre>
        </div>
      </div>
    </div>
  );
}
