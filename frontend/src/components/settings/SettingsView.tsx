import { useEffect, useState } from 'react';
import { Clock, Download, HardDrive, Play, RefreshCw, RotateCcw, Settings } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { ThemeId } from '../../types/bus';

interface AutomationRule {
  id: string;
  name: string;
  trigger_type: string;
  trigger_expr: string;
  enabled: boolean;
}

export function SettingsView() {
  const { locale, theme, setLocale, setTheme, setRoute } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [automations, setAutomations] = useState<AutomationRule[]>([]);
  const [activeProfile, setActiveProfile] = useState<string>('balanced');
  const [hwSummary, setHwSummary] = useState<string>('');
  const [backups, setBackups] = useState<{ name: string; size_kb: number; created_at: number }[]>([]);
  const [backupMsg, setBackupMsg] = useState('');
  const [updateMsg, setUpdateMsg] = useState('Checking current version...');

  async function loadBackups() {
    try {
      const r = await fetch('/api/v4/system/backups');
      if (r.ok) {
        const d = (await r.json()) as { backups?: { name: string; size_kb: number; created_at: number }[] };
        setBackups(d.backups ?? []);
      }
    } catch {
      // Offline fallback
    }
  }

  useEffect(() => {
    void loadBackups();
    void fetch('/api/v4/automations')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { automations?: AutomationRule[] } | null) => {
        if (d?.automations) setAutomations(d.automations);
      })
      .catch(() => {});
    void fetch('/api/v4/system/profile')
      .then((r) => (r.ok ? r.json() : null))
      .then((p: { active_profile?: string; hardware?: { cpu_cores?: number; ram_total_gb?: number } } | null) => {
        if (p?.active_profile) setActiveProfile(p.active_profile);
        if (p?.hardware) setHwSummary(`${p.hardware.cpu_cores ?? 2} cores · ${p.hardware.ram_total_gb ?? 8} GB RAM`);
      })
      .catch(() => {});
    void fetch('/api/health')
      .then((r) => (r.ok ? r.json() : null))
      .then((h: { version?: string } | null) => {
        setUpdateMsg(h?.version ? `v${h.version} (Current)` : 'Unknown version');
      })
      .catch(() => setUpdateMsg('Offline'));
  }, []);

  async function selectProfile(profileId: string) {
    setActiveProfile(profileId);
    await fetch('/api/v4/system/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile_id: profileId }),
    });
  }

  async function createBackupNow() {
    const resp = await fetch('/api/v4/system/backups/create', { method: 'POST', body: '{}' });
    const d = (await resp.json()) as { ok?: boolean; name?: string; error?: string };
    setBackupMsg(d.ok ? `Created backup ${d.name}` : d.error || 'Backup failed');
    await loadBackups();
  }

  async function restoreBackupNow(name: string) {
    const resp = await fetch('/api/v4/system/backups/restore', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    });
    const d = (await resp.json()) as { ok?: boolean; restored_from?: string; error?: string };
    setBackupMsg(d.ok ? `Restored cleanly from ${d.restored_from}` : d.error || 'Restore failed');
  }

  async function checkForUpdates() {
    setUpdateMsg('Checking GitHub Releases...');
    try {
      const [healthResp, ghResp] = await Promise.all([
        fetch('/api/health'),
        fetch('https://api.github.com/repos/omrshrifmo/PraXis-OS/releases/latest'),
      ]);
      const local = healthResp.ok ? ((await healthResp.json()) as { version?: string }).version : null;
      const localTag = local ? `v${local}` : 'unknown';
      if (ghResp.ok) {
        const d = (await ghResp.json()) as { tag_name?: string };
        const latest = d.tag_name ?? localTag;
        setUpdateMsg(latest === localTag ? `Up to date (${localTag})` : `Update available: ${latest} (running ${localTag})`);
      } else {
        setUpdateMsg(`Up to date (${localTag})`);
      }
    } catch {
      void fetch('/api/health')
        .then((r) => (r.ok ? r.json() : null))
        .then((h: { version?: string } | null) => setUpdateMsg(`Offline — running v${h?.version ?? '?'}`))
        .catch(() => setUpdateMsg('Offline'));
    }
  }

  const themes: { id: ThemeId; key: TranslationKey }[] = [
    { id: 'onyx-dark', key: 'theme_onyx_dark' },
    { id: 'slate-obsidian', key: 'theme_slate_obsidian' },
    { id: 'hc-terminal', key: 'theme_hc_terminal' },
    { id: 'daylight-light', key: 'theme_daylight_light' },
  ];

  return (
    <div className="max-w-4xl flex flex-col gap-5">
      <div className="flex items-center justify-between border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <Settings size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('settings_heading')}</h1>
        </div>
        <button
          type="button"
          onClick={() => setRoute('onboarding')}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
        >
          <Play size={13} className="text-primary" />
          <span>{t('nav_onboarding')}</span>
        </button>
      </div>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-medium text-ink-primary">{t('system_profile_label')}</h2>
          {hwSummary && (
            <span dir="ltr" className="font-mono text-xs text-ink-muted">
              {hwSummary}
            </span>
          )}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
          {[
            { id: 'ultra_lite', label: 'Ultra-Lite (<= 8 GB PC)' },
            { id: 'balanced', label: 'Balanced (8-16 GB PC)' },
            { id: 'full', label: 'Full Workstation (>= 16 GB)' },
          ].map((prof) => (
            <button
              key={prof.id}
              type="button"
              onClick={() => void selectProfile(prof.id)}
              className={`px-3 py-2 rounded border text-xs font-mono ${
                activeProfile === prof.id
                  ? 'bg-primary-soft border-primary text-primary'
                  : 'bg-surface-1 border-border-subtle text-ink-secondary'
              }`}
            >
              {prof.label}
            </button>
          ))}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-4">
        <h2 className="text-sm font-medium text-ink-primary">{t('settings_language')}</h2>
        <div className="grid grid-cols-2 gap-3 max-w-md">
          <button
            type="button"
            onClick={() => setLocale('en')}
            className={`px-4 py-2.5 rounded border text-sm ${
              locale === 'en' ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-1 border-border-subtle'
            }`}
          >
            {t('lang_en')}
          </button>
          <button
            type="button"
            onClick={() => setLocale('ar-EG')}
            className={`px-4 py-2.5 rounded border text-sm ${
              locale === 'ar-EG' ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-1 border-border-subtle'
            }`}
          >
            {t('lang_ar_eg')}
          </button>
        </div>

        <h2 className="text-sm font-medium text-ink-primary mt-2">{t('settings_theme')}</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {themes.map((th) => (
            <button
              key={th.id}
              type="button"
              onClick={() => setTheme(th.id)}
              className={`px-3 py-2.5 rounded border text-xs ${
                theme === th.id ? 'bg-primary-soft border-primary text-primary font-medium' : 'bg-surface-1 border-border-subtle'
              }`}
            >
              {t(th.key)}
            </button>
          ))}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-3">
        <div className="flex items-center gap-2 text-sm font-medium text-ink-primary">
          <Clock size={16} className="text-primary" />
          <span>Scheduled Automations (praxis-aegis)</span>
        </div>
        <div className="space-y-2 font-mono text-xs" dir="ltr">
          {automations.map((a) => (
            <div key={a.id} className="p-2.5 rounded bg-surface-1 border border-border-subtle flex items-center justify-between">
              <span>{a.name} ({a.trigger_type}: {a.trigger_expr})</span>
              <span className={a.enabled ? 'text-success' : 'text-ink-muted'}>{a.enabled ? 'ENABLED' : 'PAUSED'}</span>
            </div>
          ))}
          {automations.length === 0 && <div className="text-ink-muted">No scheduled automations registered yet.</div>}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-col gap-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-sm font-medium text-ink-primary">
            <HardDrive size={16} className="text-primary" />
            <span>{t('backups_heading')}</span>
          </div>
          <button
            type="button"
            onClick={() => void createBackupNow()}
            className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
          >
            {t('backups_create_btn')}
          </button>
        </div>
        {backupMsg && <div className="font-mono text-xs text-success">{backupMsg}</div>}
        <div className="space-y-2 font-mono text-xs" dir="ltr">
          {backups.map((b) => (
            <div key={b.name} className="p-2.5 rounded bg-surface-1 border border-border-subtle flex flex-wrap items-center justify-between gap-2">
              <span>
                {b.name} · {b.size_kb} KB
              </span>
              <div className="flex items-center gap-2">
                <a
                  href={`/api/v4/system/backups/${encodeURIComponent(b.name)}/download`}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded bg-surface-2 text-ink-primary hover:text-primary"
                >
                  <Download size={12} />
                  <span>{t('backups_download_btn')}</span>
                </a>
                <button
                  type="button"
                  onClick={() => void restoreBackupNow(b.name)}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded bg-surface-2 text-warning hover:underline"
                >
                  <RotateCcw size={12} />
                  <span>{t('backups_restore_btn')}</span>
                </button>
              </div>
            </div>
          ))}
          {backups.length === 0 && <div className="text-ink-muted">No backups yet.</div>}
        </div>
      </section>

      <section className="bg-surface-2 border border-border-subtle rounded-lg p-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-medium text-ink-primary">{t('updates_heading')}</h2>
          <div dir="ltr" className="font-mono text-xs text-ink-muted mt-0.5">{updateMsg}</div>
        </div>
        <button
          type="button"
          onClick={() => void checkForUpdates()}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-surface-3 border border-border-subtle text-xs text-ink-primary"
        >
          <RefreshCw size={13} />
          <span>{t('updates_check_btn')}</span>
        </button>
      </section>
    </div>
  );
}
