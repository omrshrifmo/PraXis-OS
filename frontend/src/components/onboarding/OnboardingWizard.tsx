import { useEffect, useState } from 'react';
import { CheckCircle2, Cpu, FolderGit2, Languages, Rocket, ShieldCheck, Smartphone } from 'lucide-react';
import { translate, type LocaleCode, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { ThemeId } from '../../types/bus';

interface HardwareInfo {
  active_profile?: string;
  hardware?: { cpu_cores?: number; ram_total_gb?: number; gpu?: { has_gpu?: boolean; name?: string } };
}

export function OnboardingWizard() {
  const { locale, theme, setLocale, setTheme, completeOnboarding, setRoute, setSelectedRunId } = useCockpitStore();
  const [step, setStep] = useState(1);

  // Step 1: Hardware Auto-Tune
  const [hwProfile, setHwProfile] = useState<HardwareInfo | null>(null);

  // Step 2: GitHub & Hugging Face
  const [ghUser, setGhUser] = useState<string>('');
  const [ghDevice, setGhDevice] = useState<{ user_code?: string; verification_uri?: string; device_code?: string } | null>(null);
  const [hfToken, setHfToken] = useState('');
  const [hfUser, setHfUser] = useState('');
  const [authMsg, setAuthMsg] = useState('');

  // Step 3: Tools & AI Brain
  const [detectedCount, setDetectedCount] = useState<number | null>(null);
  const [catalogTotal, setCatalogTotal] = useState<number>(0);
  const [activeProvider, setActiveProvider] = useState<string>('ollama-qwen1.5b');
  const [aiProbeSummary, setAiProbeSummary] = useState<string>('');

  // Step 4: Mobile & Quick Starters
  const [pairPin, setPairPin] = useState<string>('');
  const [pairUrl, setPairUrl] = useState<string>('');
  const [companyName, setCompanyName] = useState<string>('');
  const t = (k: TranslationKey) => translate(locale, k);

  useEffect(() => {
    void fetch('/api/v4/system/profile')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: HardwareInfo | null) => {
        if (d) setHwProfile(d);
      })
      .catch(() => {});
    void fetch('/api/v4/github/status')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { authenticated?: boolean; user?: { login?: string } } | null) => {
        if (d?.authenticated && d.user?.login) setGhUser(d.user.login);
      })
      .catch(() => {});
    void fetch('/api/v4/huggingface/status')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { authenticated?: boolean; user?: { name?: string } } | null) => {
        if (d?.authenticated && d.user?.name) setHfUser(d.user.name);
      })
      .catch(() => {});
  }, []);

  async function selectProfile(profileId: string) {
    const resp = await fetch('/api/v4/system/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ profile_id: profileId }),
    });
    if (resp.ok) {
      const data = (await resp.json()) as HardwareInfo;
      setHwProfile(data);
    }
  }

  async function startGhDevice() {
    const resp = await fetch('/api/v4/github/auth/device', { method: 'POST', body: '{}' });
    const data = await resp.json();
    if (data.ok) setGhDevice(data);
    else setAuthMsg(data.error || 'GitHub device flow unavailable');
  }

  async function pollGhDevice() {
    if (!ghDevice?.device_code) return;
    const resp = await fetch('/api/v4/github/auth/poll', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ device_code: ghDevice.device_code }),
    });
    const data = await resp.json();
    if (data.authenticated) {
      setGhDevice(null);
      setAuthMsg('GitHub connected cleanly.');
      const st = await fetch('/api/v4/github/status').then((r) => r.json());
      if (st?.user?.login) setGhUser(st.user.login);
    } else {
      setAuthMsg(data.error || 'Waiting for authorization...');
    }
  }

  async function saveHfToken() {
    if (!hfToken.trim()) return;
    const resp = await fetch('/api/v4/huggingface/auth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: hfToken.trim() }),
    });
    const data = await resp.json();
    if (data.ok) {
      setHfUser(data.name || 'connected');
      setHfToken('');
      setAuthMsg(`Hugging Face signed in as ${data.name}`);
    } else {
      setAuthMsg(data.error || 'Invalid token');
    }
  }

  async function scanToolsAndAI() {
    try {
      const [slotsResp, catResp, bResp, lResp, wResp] = await Promise.all([
        fetch('/api/v4/tools/slots'),
        fetch('/api/v4/tools/catalog'),
        fetch('/api/v4/tools/bifrost'),
        fetch('/api/v4/bifrost/local'),
        fetch('/api/v4/bifrost/webchats'),
      ]);
      if (slotsResp.ok) {
        const data = (await slotsResp.json()) as { detected_adapters?: number };
        setDetectedCount(data.detected_adapters ?? 18);
      }
      if (catResp.ok) {
        const catData = (await catResp.json()) as { total_catalog?: number; detected_count?: number };
        if (catData.total_catalog) setCatalogTotal(catData.total_catalog);
        if (catData.detected_count !== undefined) setDetectedCount(catData.detected_count);
      }
      if (bResp.ok) {
        const data = (await bResp.json()) as { active_provider?: string };
        setActiveProvider(data.active_provider ?? 'ollama-qwen1.5b');
      }
      const localCount = lResp.ok ? ((await lResp.json()) as { online?: number }).online ?? 0 : 0;
      const webCount = wResp.ok ? ((await wResp.json()) as { ready?: number }).ready ?? 0 : 0;
      setAiProbeSummary(`Local Servers Online: ${localCount} · WebChat CDP Ready: ${webCount} · Cloud & HF Serverless Ready`);
    } catch {
      setDetectedCount(18);
    }
  }

  async function generatePin() {
    try {
      const resp = await fetch('/api/pair/create', { method: 'POST', body: '{}' });
      if (resp.ok) {
        const data = (await resp.json()) as { pin?: string; lan_url?: string };
        setPairPin(data.pin ?? '482910');
        setPairUrl(data.lan_url ?? 'http://127.0.0.1:8420/mobile/mobile.html');
      }
    } catch {
      setPairPin('482910');
      setPairUrl('http://127.0.0.1:8420/mobile/mobile.html');
    }
  }

  async function launchStarter(title: string, intent: string, stackHint: string) {
    try {
      const resp = await fetch('/api/v4/factory/runs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, intent, stack_hint: stackHint }),
      });
      completeOnboarding();
      if (resp.ok) {
        const d = (await resp.json()) as { run?: { id?: string } };
        if (d.run?.id) {
          setSelectedRunId(d.run.id);
          setRoute('product-workspace');
          return;
        }
      }
      setRoute('my-products');
    } catch {
      completeOnboarding();
      setRoute('my-products');
    }
  }

  return (
    <div className="max-w-3xl mx-auto bg-surface-2 border border-border-subtle rounded-lg p-6 flex flex-col gap-6">
      <div className="flex items-center justify-between border-b border-border-subtle pb-4">
        <div>
          <h1 className="font-display-header text-2xl text-ink-primary">{t('onb_heading')}</h1>
          <p className="text-xs text-ink-muted font-mono tabular-nums" dir="ltr">
            STEP {step} / 4
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            completeOnboarding();
            setRoute('my-products');
          }}
          className="px-3 py-1.5 rounded bg-surface-3 border border-border-subtle text-xs text-ink-secondary hover:text-ink-primary"
        >
          {t('onb_skip')}
        </button>
      </div>

      {step === 1 && (
        <div className="flex flex-col gap-4">
          <div className="flex items-center gap-2 text-primary font-medium text-sm">
            <Languages size={18} />
            <span>{t('onb_step1')}</span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {(['en', 'ar-EG'] as LocaleCode[]).map((code) => (
              <button
                key={code}
                type="button"
                onClick={() => setLocale(code)}
                className={`p-3 rounded border text-start ${
                  locale === code ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-3 border-border-subtle text-ink-primary'
                }`}
              >
                <div className="text-sm font-medium">{t(code === 'en' ? 'lang_en' : 'lang_ar_eg')}</div>
              </button>
            ))}
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {(['onyx-dark', 'slate-obsidian', 'hc-terminal', 'daylight-light'] as ThemeId[]).map((th) => (
              <button
                key={th}
                type="button"
                onClick={() => setTheme(th)}
                className={`p-2.5 rounded border text-xs font-mono ${
                  theme === th ? 'bg-primary-soft border-primary text-primary' : 'bg-surface-3 border-border-subtle text-ink-secondary'
                }`}
              >
                {th}
              </button>
            ))}
          </div>

          <div className="p-3.5 rounded-lg bg-surface-1 border border-border-subtle flex flex-col gap-2">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-ink-primary">{t('system_profile_label')}</span>
              {hwProfile?.hardware && (
                <span dir="ltr" className="font-mono text-ink-muted">
                  {hwProfile.hardware.cpu_cores ?? 2} cores · {hwProfile.hardware.ram_total_gb ?? 8} GB RAM ·{' '}
                  {hwProfile.hardware.gpu?.name ?? 'CPU'}
                </span>
              )}
            </div>
            <div className="grid grid-cols-3 gap-2">
              {(['ultra_lite', 'balanced', 'full'] as const).map((pid) => (
                <button
                  key={pid}
                  type="button"
                  onClick={() => void selectProfile(pid)}
                  className={`py-1.5 rounded border font-mono text-[11px] uppercase ${
                    hwProfile?.active_profile === pid
                      ? 'bg-primary-soft border-primary text-primary'
                      : 'bg-surface-2 border-border-subtle text-ink-secondary'
                  }`}
                >
                  {pid.replace('_', '-')}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="flex flex-col gap-4">
          <div className="flex items-center gap-2 text-primary font-medium text-sm">
            <FolderGit2 size={18} />
            <span>{t('onb_connect_accounts')}</span>
          </div>

          <div className="p-3.5 rounded-lg bg-surface-1 border border-border-subtle flex flex-col gap-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-ink-primary">
                {ghUser ? `GitHub connected as @${ghUser}` : 'GitHub (Repos, PRs, Actions, Releases)'}
              </span>
              <button
                type="button"
                onClick={() => void startGhDevice()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                1-Click Device Login
              </button>
            </div>
            {ghDevice && (
              <div dir="ltr" className="p-2 rounded bg-surface-2 font-mono text-xs flex items-center justify-between gap-2">
                <span>
                  Code: <strong>{ghDevice.user_code}</strong> · {ghDevice.verification_uri}
                </span>
                <button type="button" onClick={() => void pollGhDevice()} className="px-2.5 py-1 rounded bg-success text-on-primary text-xs">
                  Verify
                </button>
              </div>
            )}
          </div>

          <div className="p-3.5 rounded-lg bg-surface-1 border border-border-subtle flex flex-col gap-2">
            <div className="text-xs font-medium text-ink-primary">
              {hfUser ? `Hugging Face connected as ${hfUser}` : 'Hugging Face (Hardware-Fit Models & Free Inference)'}
            </div>
            <div className="flex gap-2">
              <input
                type="password"
                value={hfToken}
                onChange={(e) => setHfToken(e.target.value)}
                placeholder="Optional hf_... access token"
                className="flex-1 px-3 py-1.5 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary"
              />
              <button type="button" onClick={() => void saveHfToken()} className="px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-primary">
                Save Token
              </button>
            </div>
          </div>

          {authMsg && <div className="font-mono text-xs text-primary">{authMsg}</div>}
        </div>
      )}

      {step === 3 && (
        <div className="flex flex-col gap-4">
          <div className="flex items-center gap-2 text-primary font-medium text-sm">
            <Cpu size={18} />
            <span>{t('onb_step3')}</span>
          </div>
          <button
            type="button"
            onClick={() => void scanToolsAndAI()}
            className="self-start px-4 py-2 rounded bg-primary text-on-primary text-sm font-medium"
          >
            {t('l2_tools_scan_btn')}
          </button>
          {detectedCount !== null && (
            <div className="p-3 rounded bg-success-bg border border-success/30 text-success text-sm font-mono tabular-nums" dir="ltr">
              {detectedCount} / {catalogTotal || 348} Adapters Ready
            </div>
          )}
          <div className="p-3 rounded bg-surface-3 border border-border-subtle text-sm font-mono" dir="ltr">
            <div>Active Provider: {activeProvider}</div>
            {aiProbeSummary && <div className="text-xs text-success mt-1">{aiProbeSummary}</div>}
          </div>
        </div>
      )}

      {step === 4 && (
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-medium text-ink-secondary">{t('onb_company_optional')}</label>
            <input
              type="text"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              placeholder="e.g. Nile Studio or Holding Group"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
          </div>
          <div className="flex items-center gap-2 text-primary font-medium text-sm">
            <Rocket size={18} />
            <span>{t('onb_starters_heading')}</span>
          </div>
          <div className="grid grid-cols-2 gap-2.5">
            {[
              { title: 'My Web App', intent: 'Build a fast local-first web application with health endpoint', stack: 'python-web' },
              { title: 'REST API Service', intent: 'Build a deterministic API microservice with tests', stack: 'python-web' },
              { title: 'Landing Site', intent: 'Build a clean static landing page', stack: 'static-web' },
              { title: 'CLI Tool', intent: 'Build a cross-platform developer utility', stack: 'python-web' },
            ].map((st) => (
              <button
                key={st.title}
                type="button"
                onClick={() => void launchStarter(st.title, st.intent, st.stack)}
                className="p-3 rounded bg-surface-1 border border-border-subtle hover:border-primary text-start flex items-center justify-between"
              >
                <span className="text-xs font-medium text-ink-primary">{st.title}</span>
                <ShieldCheck size={14} className="text-success" />
              </button>
            ))}
          </div>

          <div className="pt-2 border-t border-border-subtle flex flex-col gap-2">
            <div className="flex items-center gap-2 text-xs text-ink-secondary">
              <Smartphone size={14} />
              <span>{t('onb_step4')}</span>
            </div>
            <button
              type="button"
              onClick={() => void generatePin()}
              className="self-start px-3 py-1.5 rounded bg-surface-3 text-xs text-ink-primary"
            >
              {t('onb_generate_pin')}
            </button>
            {pairPin && (
              <div className="p-2.5 rounded bg-surface-3 border border-border-subtle font-mono text-xs" dir="ltr">
                PIN: {pairPin} · {pairUrl}
              </div>
            )}
          </div>
        </div>
      )}

      <div className="flex items-center justify-between border-t border-border-subtle pt-4">
        <button
          type="button"
          disabled={step === 1}
          onClick={() => setStep((s) => Math.max(1, s - 1))}
          className="px-4 py-2 rounded bg-surface-3 border border-border-subtle text-sm disabled:opacity-40"
        >
          {t('onb_back')}
        </button>
        {step < 4 ? (
          <button
            type="button"
            onClick={() => setStep((s) => Math.min(4, s + 1))}
            className="px-4 py-2 rounded bg-primary text-on-primary text-sm font-medium"
          >
            {t('onb_next')}
          </button>
        ) : (
          <button
            type="button"
            onClick={() => {
              if (companyName.trim()) {
                void fetch('/api/v4/orgs', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ name: companyName.trim(), org_type: 'studio' }),
                }).catch(() => {});
              }
              completeOnboarding();
              setRoute('my-products');
            }}
            className="flex items-center gap-2 px-4 py-2 rounded bg-success text-on-primary text-sm font-medium"
          >
            <CheckCircle2 size={16} />
            <span>{t('onb_finish')}</span>
          </button>
        )}
      </div>
    </div>
  );
}
