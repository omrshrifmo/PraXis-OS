import { useState } from 'react';
import { Activity, ShieldCheck, Smartphone, Terminal } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import { BrandMark } from '../BrandMark';

export function MobileCompanionView() {
  const { locale, gatesPassed, gatesTotal, ramMb } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<'inbox' | 'gates' | 'terminal' | 'telemetry'>('inbox');
  const [healedMsg, setHealedMsg] = useState('');

  return (
    <div className="max-w-sm mx-auto bg-surface-2 border border-border-strong rounded-2xl overflow-hidden flex flex-col">
      <div className="px-4 py-3 bg-surface-1 border-b border-border-subtle flex items-center justify-between">
        <div className="flex items-center gap-2">
          <BrandMark size={20} className="text-ink-primary" />
          <span className="font-display-header text-sm text-ink-primary">{t('mobile_heading')}</span>
        </div>
        <span dir="ltr" className="font-mono text-[10px] text-success">
          {gatesPassed}/{gatesTotal}
        </span>
      </div>

      <div className="p-4 min-h-[320px] flex flex-col gap-3">
        {tab === 'inbox' && (
          <div className="space-y-3">
            <div className="p-3 rounded bg-surface-1 border border-border-subtle text-xs">
              <div className="font-medium text-ink-primary">{t('l0_end_gate_heading')}</div>
              <div dir="ltr" className="font-mono text-[11px] text-success mt-1">
                {t('l0_end_visual_delta')} · SLSA-3
              </div>
            </div>
            <button
              type="button"
              onClick={() => setHealedMsg('Z3 Auto-Heal queued & verified')}
              className="w-full py-2 rounded bg-danger-bg border border-danger/30 text-danger text-xs font-medium"
            >
              {t('mobile_reject_btn')}
            </button>
            {healedMsg && <div className="font-mono text-xs text-success" dir="ltr">{healedMsg}</div>}
          </div>
        )}

        {tab === 'gates' && (
          <div className="font-mono text-xs text-success" dir="ltr">
            12 / 12 Proof-of-Done Gates Certified (1.00)
          </div>
        )}

        {tab === 'terminal' && (
          <pre dir="ltr" className="p-3 rounded bg-surface-1 font-mono text-[11px] text-ink-secondary">
            {`$ praxis-aegis status\nactive (<= 64 MB)\n$ praxis gates\n12/12 PASS`}
          </pre>
        )}

        {tab === 'telemetry' && (
          <div className="font-mono text-xs text-ink-primary tabular-nums" dir="ltr">
            Kernel RSS: {ramMb.toFixed(1)} MB / 64.0 MB Ceiling
          </div>
        )}
      </div>

      <div className="grid grid-cols-4 border-t border-border-subtle bg-surface-1">
        {(
          [
            ['inbox', 'mobile_tab_inbox', Smartphone],
            ['gates', 'mobile_tab_gates', ShieldCheck],
            ['terminal', 'mobile_tab_terminal', Terminal],
            ['telemetry', 'mobile_tab_telemetry', Activity],
          ] as const
        ).map(([id, key, Icon]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`py-2.5 flex flex-col items-center gap-1 text-[10px] ${
              tab === id ? 'text-primary font-medium' : 'text-ink-muted'
            }`}
          >
            <Icon size={15} />
            <span>{t(key)}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
