import { useState } from 'react';
import { Play, ShieldCheck } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

export function GatesVerificationView() {
  const { locale, gates, refreshCockpit } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [running, setRunning] = useState(false);

  async function runLiveAudit() {
    setRunning(true);
    try {
      await fetch('/api/v4/gates?run=1');
      await refreshCockpit();
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <ShieldCheck size={20} className="text-success" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l3_gates_heading')}</h1>
        </div>
        <button
          type="button"
          disabled={running}
          onClick={() => void runLiveAudit()}
          className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-success text-on-primary text-xs font-medium disabled:opacity-50"
        >
          <Play size={14} />
          <span>{t('l3_gates_run_btn')}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
        {gates.map((gate) => (
          <div key={gate.id} className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2">
            <div className="flex items-center justify-between">
              <span dir="ltr" className="font-mono text-xs text-primary">
                GATE {String(gate.id).padStart(2, '0')}
              </span>
              <span
                dir="ltr"
                className={`px-2 py-0.5 rounded font-mono text-[11px] tabular-nums ${
                  gate.passed ? 'bg-success-bg text-success' : 'bg-danger-bg text-danger'
                }`}
              >
                {gate.passed ? 'PASS' : 'FAIL'} · {gate.score.toFixed(2)}
              </span>
            </div>
            <div className="font-medium text-sm text-ink-primary">{gate.name}</div>
            <div className="text-xs text-ink-secondary">{gate.description}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
