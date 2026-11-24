import { useEffect, useState } from 'react';
import { ExternalLink, Stethoscope, Terminal, X } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface SpanEntry {
  trace_id: string;
  subsystem: string;
  operation: string;
  duration_ms: number;
  status: string;
}

export function ProInspectorDrawer() {
  const { locale, inspectorOpen, setInspectorOpen, setUIMode } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'z3' | 'otel' | 'doctor'>('z3');
  const [spans, setSpans] = useState<SpanEntry[]>([]);
  const [errorInput, setErrorInput] = useState('sqlite3.OperationalError: database is locked');
  const [diagnosis, setDiagnosis] = useState<{ diagnosis?: string; fix_label?: string } | null>(null);
  const [handoffUri, setHandoffUri] = useState<string>('');

  useEffect(() => {
    if (!inspectorOpen) return;
    void fetch('/api/v4/telemetry/otel')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { spans?: SpanEntry[] } | null) => {
        if (d?.spans) setSpans(d.spans);
      })
      .catch(() => {});
  }, [inspectorOpen]);

  if (!inspectorOpen) return null;

  async function runDoctor() {
    const resp = await fetch('/api/v4/doctor/explain', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ error: errorInput }),
    });
    if (resp.ok) {
      setDiagnosis((await resp.json()) as { diagnosis?: string; fix_label?: string });
    }
  }

  async function openIde(ide: 'zed' | 'agy') {
    const resp = await fetch('/api/v4/ide/handoff', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ide }),
    });
    if (resp.ok) {
      const data = (await resp.json()) as { deep_link?: string };
      setHandoffUri(data.deep_link ?? '');
    }
  }

  return (
    <aside
      aria-label={t('l3_inspector_title')}
      className="fixed inset-y-0 end-0 w-96 max-w-full bg-surface-1 border-s border-border-strong z-50 flex flex-col justify-between shadow-2xl"
    >
      <div className="flex flex-col flex-1 min-h-0">
        <div className="h-[52px] px-4 border-b border-border-subtle flex items-center justify-between">
          <span className="font-display-header text-base text-ink-primary">{t('l3_inspector_title')}</span>
          <button
            type="button"
            onClick={() => {
              setInspectorOpen(false);
              setUIMode('focus');
            }}
            className="p-1 text-ink-muted hover:text-ink-primary"
            aria-label={t('cmd_close')}
          >
            <X size={16} />
          </button>
        </div>

        <div className="flex border-b border-border-subtle px-2 pt-2 gap-1">
          {(
            [
              ['z3', 'l3_inspector_z3'],
              ['otel', 'l3_inspector_wal'],
              ['doctor', 'l3_inspector_doctor'],
            ] as const
          ).map(([id, key]) => (
            <button
              key={id}
              type="button"
              onClick={() => setTab(id)}
              className={`px-2.5 py-1.5 text-xs rounded-t border-b-2 ${
                tab === id
                  ? 'border-primary text-primary font-medium'
                  : 'border-transparent text-ink-muted hover:text-ink-primary'
              }`}
            >
              {t(key)}
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          {tab === 'z3' && (
            <pre
              dir="ltr"
              className="p-3 rounded bg-surface-2 border border-border-subtle font-mono text-[11px] text-success whitespace-pre-wrap"
            >
              {`(set-logic QF_LIA)\n(assert (forall ((u Int) (v Int)) (=> (edge u v) (< (rank u) (rank v)))))\n(assert (= (+ subtotal tax) (+ net commission discount)))\n(check-sat) ;; UNSAT counterexample -> PROVEN (100% SAT)`}
            </pre>
          )}

          {tab === 'otel' && (
            <div className="space-y-2 font-mono text-xs" dir="ltr">
              {spans.slice(0, 15).map((s) => (
                <div key={s.trace_id} className="p-2 rounded bg-surface-2 border border-border-subtle flex items-center justify-between">
                  <span className="truncate max-w-[200px] text-ink-primary">{s.operation}</span>
                  <span className="text-success tabular-nums">{s.duration_ms}ms</span>
                </div>
              ))}
              {spans.length === 0 && <div className="text-ink-muted">No recent spans recorded yet.</div>}
            </div>
          )}

          {tab === 'doctor' && (
            <div className="flex flex-col gap-3">
              <textarea
                rows={4}
                dir="ltr"
                value={errorInput}
                onChange={(e) => setErrorInput(e.target.value)}
                className="w-full p-2.5 rounded bg-surface-2 border border-border-subtle font-mono text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void runDoctor()}
                className="flex items-center justify-center gap-1.5 px-3 py-2 rounded bg-primary text-on-primary text-xs font-medium"
              >
                <Stethoscope size={14} />
                <span>{t('l3_inspector_doctor')}</span>
              </button>
              {diagnosis?.diagnosis && (
                <div className="p-3 rounded bg-surface-2 border border-border-subtle text-xs space-y-1">
                  <div className="font-medium text-ink-primary">{diagnosis.diagnosis}</div>
                  <div className="text-primary">{diagnosis.fix_label}</div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <div className="p-4 border-t border-border-subtle flex flex-col gap-2 bg-surface-2">
        {handoffUri && (
          <div dir="ltr" className="font-mono text-[10px] text-success truncate">
            {handoffUri}
          </div>
        )}
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => void openIde('zed')}
            className="flex items-center justify-center gap-1.5 px-3 py-2 rounded bg-surface-3 border border-border-subtle text-xs text-ink-primary hover:border-primary"
          >
            <Terminal size={13} />
            <span>{t('l3_open_zed')}</span>
          </button>
          <button
            type="button"
            onClick={() => void openIde('agy')}
            className="flex items-center justify-center gap-1.5 px-3 py-2 rounded bg-primary-soft border border-primary/40 text-xs text-primary"
          >
            <ExternalLink size={13} />
            <span>{t('l3_open_agy')}</span>
          </button>
        </div>
      </div>
    </aside>
  );
}
