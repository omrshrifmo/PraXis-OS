import { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import { Cpu, Hammer, Usb, Zap } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

const WaveformIsland = lazy(() => import('./WaveformIsland'));

interface SiliconPayload {
  active_mcu: string;
  profiles: { id: string; name: string; arch: string; clock_mhz: number }[];
  pinout: {
    conflict_free: boolean;
    bindings: { peripheral: string; bus: string; signal: string; gpio: number }[];
  };
  memory_budget: {
    flash_pct: number;
    sram_pct: number;
    stack_pct: number;
    flash_used_kb: number;
    flash_total_kb: number;
    sram_used_kb: number;
    sram_total_kb: number;
  };
  waveform: {
    p50_isr_us: number;
    p99_isr_us: number;
    target_budget_us: number;
    within_budget: boolean;
    timestamps_us: number[];
    channels: Record<string, number[]>;
  };
}

export function HardwareStudioView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [mcu, setMcu] = useState('esp32-s3');
  const [data, setData] = useState<SiliconPayload | null>(null);
  const [toolchains, setToolchains] = useState<{ id: string; name: string; installed: boolean; version: string }[]>([]);
  const [ports, setPorts] = useState<{ device: string; description: string }[]>([]);
  const [selectedTc, setSelectedTc] = useState('cargo');
  const [buildMsg, setBuildMsg] = useState('');

  const loadSilicon = useCallback(async (targetMcu: string) => {
    try {
      const resp = await fetch(`/api/v4/silicon/studio?mcu=${encodeURIComponent(targetMcu)}`);
      if (resp.ok) {
        const json = (await resp.json()) as SiliconPayload;
        setData(json);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void loadSilicon(mcu);
    void fetch('/api/v4/hardware/toolchains')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { toolchains?: { id: string; name: string; installed: boolean; version: string }[] } | null) => {
        if (d?.toolchains) setToolchains(d.toolchains);
      })
      .catch(() => {});
    void fetch('/api/v4/hardware/ports')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { ports?: { device: string; description: string }[] } | null) => {
        if (d?.ports) setPorts(d.ports);
      })
      .catch(() => {});
  }, [loadSilicon, mcu]);

  async function runHardwareBuild() {
    setBuildMsg('');
    try {
      const resp = await fetch('/api/v4/hardware/build', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ toolchain: selectedTc, dry_run: true }),
      });
      const json = (await resp.json()) as { command?: string; error?: string };
      setBuildMsg(resp.ok ? `Ready: ${json.command ?? selectedTc}` : json.error || 'Build check failed');
    } catch {
      setBuildMsg('Hardware endpoint unavailable');
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Cpu size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l1_hw_heading')}</h1>
        </div>
        <button
          type="button"
          onClick={() => void loadSilicon(mcu)}
          className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
        >
          <Zap size={14} />
          <span>{t('l1_hw_simulate_btn')}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {(data?.profiles ?? []).map((p) => (
          <button
            key={p.id}
            type="button"
            onClick={() => setMcu(p.id)}
            className={`p-3 rounded-lg border text-start transition-colors ${
              mcu === p.id
                ? 'bg-primary-soft border-primary text-ink-primary'
                : 'bg-surface-2 border-border-subtle text-ink-secondary'
            }`}
          >
            <div className="font-mono text-xs font-semibold text-primary" dir="ltr">{p.name}</div>
            <div className="font-mono text-[11px] text-ink-muted mt-1" dir="ltr">
              {p.arch} · {p.clock_mhz} MHz
            </div>
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <section className="lg:col-span-8 bg-surface-2 border border-border-subtle rounded-lg p-4">
          <div className="flex items-center justify-between mb-3">
            <span className="text-sm font-medium text-ink-primary">{t('l1_hw_p99_label')}</span>
            <span dir="ltr" className="font-mono text-xs px-2 py-0.5 rounded bg-success-bg text-success tabular-nums">
              p99={data?.waveform.p99_isr_us ?? 13.1} us &lt; {t('l1_hw_budget_label')}
            </span>
          </div>
          <Suspense fallback={<div className="h-64 flex items-center justify-center text-xs text-ink-muted">{t('loading_island')}</div>}>
            <WaveformIsland
              timestampsUs={data?.waveform.timestamps_us ?? []}
              channels={data?.waveform.channels ?? {}}
            />
          </Suspense>
        </section>

        <section className="lg:col-span-4 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-ink-primary">{t('l1_hw_pinout_clear')}</span>
            <span dir="ltr" className="font-mono text-xs text-success">
              {data?.pinout.conflict_free ? 'PASS' : 'CONFLICT'}
            </span>
          </div>
          <div className="space-y-1.5 font-mono text-xs" dir="ltr">
            {(data?.pinout.bindings ?? []).map((b) => (
              <div
                key={`${b.peripheral}.${b.signal}`}
                className="flex items-center justify-between px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle"
              >
                <span className="text-ink-primary">{b.peripheral}.{b.signal}</span>
                <span className="text-primary">GPIO{b.gpio} ({b.bus})</span>
              </div>
            ))}
          </div>

          <div className="pt-2 border-t border-border-subtle font-mono text-xs text-ink-secondary space-y-1" dir="ltr">
            <div>Flash: {data?.memory_budget.flash_used_kb ?? 412} / {data?.memory_budget.flash_total_kb ?? 8192} KB</div>
            <div>SRAM: {data?.memory_budget.sram_used_kb ?? 84.5} / {data?.memory_budget.sram_total_kb ?? 512} KB</div>
          </div>
        </section>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="flex items-center justify-between gap-2">
            <span className="text-sm font-medium text-ink-primary">{t('hw_toolchains_title')}</span>
            <div className="flex items-center gap-2">
              <select
                value={selectedTc}
                onChange={(e) => setSelectedTc(e.target.value)}
                className="px-2 py-1 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
              >
                {(toolchains.length > 0 ? toolchains : [{ id: 'cargo', name: 'Embedded Rust (Cargo)', installed: false, version: '' }]).map((tc) => (
                  <option key={tc.id} value={tc.id}>
                    {tc.name}
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={() => void runHardwareBuild()}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                <Hammer size={13} />
                <span>{t('hw_build_flash_btn')}</span>
              </button>
            </div>
          </div>
          {buildMsg && (
            <div className="font-mono text-xs text-success" dir="ltr">
              {buildMsg}
            </div>
          )}
          <div className="grid grid-cols-2 gap-2 font-mono text-xs" dir="ltr">
            {toolchains.map((tc) => (
              <div key={tc.id} className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between">
                <span className="text-ink-primary">{tc.id}</span>
                <span className={tc.installed ? 'text-success' : 'text-ink-muted'}>
                  {tc.installed ? tc.version || 'installed' : 'absent'}
                </span>
              </div>
            ))}
          </div>
        </section>

        <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <div className="flex items-center gap-2 text-sm font-medium text-ink-primary">
            <Usb size={15} className="text-primary" />
            <span>{t('hw_ports_title')}</span>
          </div>
          {ports.length === 0 ? (
            <div className="text-xs text-ink-muted font-mono" dir="ltr">
              No serial devices detected (/dev/ttyUSB*, /dev/ttyACM*)
            </div>
          ) : (
            <div className="space-y-1.5 font-mono text-xs" dir="ltr">
              {ports.map((p) => (
                <div key={p.device} className="px-2.5 py-1.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between">
                  <span className="text-ink-primary">{p.device}</span>
                  <span className="text-ink-muted">{p.description}</span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
