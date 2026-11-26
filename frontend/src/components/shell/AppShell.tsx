import { useEffect, useState, type ReactNode } from 'react';
import {
  Activity,
  Bot,
  Brain,
  Building2,
  Compass,
  Cpu,
  Database,
  FolderKanban,
  GitBranch,
  Layers,
  PenTool,
  Plug,
  Radio,
  Router,
  Settings,
  Shield,
  ShieldCheck,
  Smartphone,
  Terminal,
  Wrench,
} from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { RouteId, ThemeId, ZoomLevel } from '../../types/bus';
import { BrandMark } from '../BrandMark';

interface NavEntry {
  id: RouteId;
  labelKey: TranslationKey;
  code: string;
  icon: typeof Activity;
  badge?: string;
  proOnly?: boolean;
}

const NAV_ITEMS: NavEntry[] = [
  { id: 'my-products', labelKey: 'nav_my_products', code: 'PRX-00', icon: FolderKanban },
  { id: 'companies', labelKey: 'nav_companies', code: 'PRX-00B', icon: Building2 },
  { id: 'factory-floor', labelKey: 'nav_factory_floor', code: 'PRX-01', icon: Activity },
  { id: 'projects', labelKey: 'nav_projects', code: 'PRX-02', icon: FolderKanban, proOnly: true },
  { id: 'architecture', labelKey: 'nav_architecture', code: 'PRX-03', icon: Layers, proOnly: true },
  { id: 'studio', labelKey: 'nav_visual_studio', code: 'PRX-04', icon: PenTool, proOnly: true },
  { id: 'hardware', labelKey: 'nav_hardware', code: 'PRX-05', icon: Cpu, proOnly: true },
  { id: 'workflows', labelKey: 'nav_workflows', code: 'PRX-06', icon: GitBranch, proOnly: true },
  { id: 'swarm', labelKey: 'nav_swarm', code: 'PRX-07', icon: Bot, badge: '22', proOnly: true },
  { id: 'tools', labelKey: 'nav_tool_hub', code: 'PRX-08', icon: Wrench, badge: '348' },
  { id: 'bifrost', labelKey: 'nav_bifrost', code: 'PRX-09', icon: Router },
  { id: 'integrations', labelKey: 'nav_integrations', code: 'PRX-10', icon: Plug },
  { id: 'knowledge', labelKey: 'nav_knowledge', code: 'PRX-11', icon: Database },
  { id: 'mind', labelKey: 'nav_mind', code: 'PRX-12', icon: Brain, proOnly: true },
  { id: 'genesis', labelKey: 'nav_genesis', code: 'PRX-13', icon: Compass, proOnly: true },
  { id: 'aegis', labelKey: 'nav_aegis', code: 'PRX-14', icon: Shield, proOnly: true },
  { id: 'remote', labelKey: 'nav_remote', code: 'PRX-15', icon: Radio, proOnly: true },
  { id: 'gates', labelKey: 'nav_gates', code: 'PRX-16', icon: ShieldCheck, badge: '12/12', proOnly: true },
  { id: 'settings', labelKey: 'nav_settings', code: 'PRX-17', icon: Settings },
];

const THEMES: ThemeId[] = ['onyx-dark', 'slate-obsidian', 'hc-terminal', 'daylight-light'];
const ZOOMS: ZoomLevel[] = ['L0', 'L1', 'L2', 'L3'];

export function AppShell({ children }: { children: ReactNode }) {
  const {
    route,
    zoom,
    uiMode,
    theme,
    locale,
    ramMb,
    latencyMs,
    gatesPassed,
    gatesTotal,
    activeProvider,
    failoverActive,
    activeOrgId,
    activeBrandId,
    setRoute,
    setZoom,
    setUIMode,
    setTheme,
    setLocale,
    setPaletteOpen,
    setInspectorOpen,
    setPortfolioContext,
  } = useCockpitStore();

  const [orgs, setOrgs] = useState<{ id: string; name: string }[]>([]);
  const [brands, setBrands] = useState<{ id: string; org_id: string; name: string }[]>([]);
  const [focusMode, setFocusMode] = useState<boolean>(() => {
    try {
      const saved = window.localStorage.getItem('praxis_focus_mode');
      return saved === null ? true : saved === 'true';
    } catch {
      return true;
    }
  });

  const FOCUS_IDS = new Set<RouteId>(['my-products', 'factory-floor', 'aegis', 'settings']);

  useEffect(() => {
    let active = true;
    void fetch('/api/v4/portfolio/tree')
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { organizations?: { id: string; name: string }[]; brands?: { id: string; org_id: string; name: string }[] } | null) => {
        if (!active || !d) return;
        setOrgs(d.organizations ?? []);
        setBrands(d.brands ?? []);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [route]);

  const t = (k: TranslationKey) => translate(locale, k);

  return (
    <div className="min-h-screen bg-canvas text-ink-primary flex">
      {/* Logical-start 240px navigation rail */}
      <aside className="fixed inset-y-0 start-0 w-60 bg-surface-1 border-e border-border-subtle z-40 flex flex-col justify-between select-none">
        <div className="flex-1 min-h-0 flex flex-col">
          <div className="h-[52px] px-4 flex items-center justify-between border-b border-border-subtle shrink-0">
            <div className="flex items-center gap-2.5 min-w-0">
              <BrandMark size={24} className="text-ink-primary shrink-0" />
              <div className="flex flex-col min-w-0">
                <span className="font-display-header text-base uppercase tracking-tight text-ink-primary leading-none truncate">
                  {t('brand_name')}
                </span>
                <span className="font-mono text-[10px] text-ink-muted leading-none mt-1 truncate" dir="ltr">
                  {t('kernel_release')}
                </span>
              </div>
            </div>
          </div>

          <div className="px-2 pt-2 flex items-center gap-1">
            <button
              type="button"
              data-testid="focus-mode-toggle"
              onClick={() =>
                setFocusMode((v) => {
                  const next = !v;
                  try {
                    window.localStorage.setItem('praxis_focus_mode', String(next));
                  } catch {
                    // ignore storage errors in headless tests
                  }
                  return next;
                })
              }
              className={`flex-1 px-2 py-1 rounded text-[11px] font-mono border transition-colors ${
                focusMode
                  ? 'bg-primary-soft text-primary border-primary/30'
                  : 'bg-surface-2 text-ink-secondary border-border-subtle hover:text-ink-primary'
              }`}
            >
              {t('focus_mode_toggle')}
            </button>
            <button
              type="button"
              data-testid="all-workspaces-btn"
              onClick={() => setPaletteOpen(true)}
              className="px-2 py-1 rounded text-[11px] font-mono bg-surface-2 text-ink-secondary border border-border-subtle hover:text-ink-primary"
            >
              {t('all_workspaces_btn')}
            </button>
          </div>

          <nav aria-label="Main navigation" className="flex-1 overflow-y-auto p-2 flex flex-col gap-0.5">
            {NAV_ITEMS.filter((item) =>
              focusMode ? FOCUS_IDS.has(item.id) : uiMode === 'pro' || !item.proOnly,
            ).map((item) => {
              const Icon = item.icon;
              const active = route === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setRoute(item.id)}
                  className={`w-full flex items-center justify-between px-2.5 py-2 rounded text-[13px] transition-colors text-start ${
                    active
                      ? 'bg-primary-soft text-primary border border-primary/30 font-medium'
                      : 'text-ink-secondary hover:bg-surface-2 hover:text-ink-primary border border-transparent'
                  }`}
                >
                  <span className="flex items-center gap-2.5 min-w-0">
                    <Icon size={16} className="shrink-0" />
                    <span className="truncate">{t(item.labelKey)}</span>
                  </span>
                  <span
                    dir="ltr"
                    className={`font-mono text-[10px] px-1.5 py-0.5 rounded tabular-nums ${
                      item.badge ? 'bg-success-bg text-success' : 'text-ink-muted'
                    }`}
                  >
                    {item.badge ?? item.code}
                  </span>
                </button>
              );
            })}
          </nav>
        </div>

        <div className="border-t border-border-subtle p-2 flex flex-col gap-1.5">
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={() => setRoute('mobile-app')}
              className="flex-1 flex items-center gap-2 px-2.5 py-1.5 rounded text-xs text-ink-secondary hover:bg-surface-2 hover:text-ink-primary transition-colors text-start"
            >
              <Smartphone size={14} className="shrink-0" />
              <span className="truncate">{t('nav_mobile')}</span>
            </button>
            <button
              type="button"
              onClick={() => setRoute('settings')}
              className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded text-xs transition-colors ${
                route === 'settings'
                  ? 'bg-primary-soft text-primary'
                  : 'text-ink-secondary hover:bg-surface-2 hover:text-ink-primary'
              }`}
              aria-label={t('nav_settings')}
            >
              <Settings size={14} />
            </button>
          </div>

          <div
            className="px-2.5 py-2 rounded bg-surface-2 border border-border-subtle flex flex-col gap-1"
            data-testid="kernel-pulse-footer"
          >
            <div className="flex items-center justify-between font-mono text-[10px] text-ink-muted">
              <span className="flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-success" />
                <span>{t('footer_pulse')}</span>
              </span>
              <span>{t('footer_sync')}</span>
            </div>
            <div className="font-mono text-[11px] text-ink-secondary tabular-nums flex items-center justify-between" dir="ltr">
              <span>{latencyMs.toFixed(2)}ms</span>
              <span>·</span>
              <span>{ramMb.toFixed(1)}/64 MB</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main workspace offset cleanly from logical start */}
      <div className="flex-1 ps-60 flex flex-col min-w-0">
        <header className="sticky top-0 h-[52px] bg-surface-1/95 backdrop-blur border-b border-border-subtle z-30 px-4 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setPaletteOpen(true)}
              data-testid="cmd-palette-trigger"
              className="flex items-center gap-2.5 px-3 h-8 rounded bg-surface-2 border border-border-subtle hover:border-border-strong text-ink-secondary text-xs transition-colors"
            >
              <Terminal size={14} className="text-primary shrink-0" />
              <span className="truncate max-w-xs">{t('topbar_search_placeholder')}</span>
              <kbd dir="ltr" className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-surface-3 text-ink-primary">
                ⌘K
              </kbd>
            </button>

            <div className="hidden xl:flex items-center bg-surface-2 p-0.5 rounded border border-border-subtle">
              {ZOOMS.map((z) => (
                <button
                  key={z}
                  type="button"
                  onClick={() => setZoom(z)}
                  className={`px-2 py-0.5 rounded font-mono text-[11px] transition-colors ${
                    zoom === z ? 'bg-primary-soft text-primary font-medium' : 'text-ink-muted hover:text-ink-primary'
                  }`}
                >
                  {z}
                </button>
              ))}
            </div>

            <select
              aria-label={t('portfolio_all_companies')}
              data-testid="portfolio-context-select"
              value={activeBrandId ? `brand:${activeBrandId}` : activeOrgId ? `org:${activeOrgId}` : ''}
              onChange={(e) => {
                const v = e.target.value;
                if (!v) setPortfolioContext(null, null);
                else if (v.startsWith('org:')) setPortfolioContext(v.slice(4), null);
                else if (v.startsWith('brand:')) {
                  const bid = v.slice(6);
                  const b = brands.find((x) => x.id === bid);
                  setPortfolioContext(b?.org_id ?? activeOrgId, bid);
                }
              }}
              className="hidden lg:block px-2 py-1 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary max-w-[170px]"
            >
              <option value="">{t('portfolio_all_companies')}</option>
              {orgs.map((o) => (
                <option key={o.id} value={`org:${o.id}`}>
                  {o.name}
                </option>
              ))}
              {brands.map((b) => (
                <option key={b.id} value={`brand:${b.id}`}>
                  ↳ {b.name}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <div className="flex items-center bg-surface-2 p-0.5 rounded border border-border-subtle">
              <button
                type="button"
                onClick={() => setUIMode('focus')}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  uiMode === 'focus' ? 'bg-surface-3 text-ink-primary' : 'text-ink-muted hover:text-ink-primary'
                }`}
              >
                {t('topbar_mode_focus')}
              </button>
              <button
                type="button"
                onClick={() => {
                  setUIMode('pro');
                  setInspectorOpen(true);
                }}
                className={`px-2.5 py-1 rounded text-xs font-medium transition-colors ${
                  uiMode === 'pro' ? 'bg-surface-3 text-primary' : 'text-ink-muted hover:text-ink-primary'
                }`}
              >
                {t('topbar_mode_pro')}
              </button>
            </div>

            <div
              dir="ltr"
              className="hidden md:flex items-center gap-1.5 px-2.5 py-1 rounded bg-surface-2 border border-border-subtle font-mono text-[11px] text-ink-secondary"
              title="Bifrost inference status"
            >
              <span className={`w-1.5 h-1.5 rounded-full ${failoverActive ? 'bg-warning' : 'bg-info'}`} />
              <span>{activeProvider}</span>
            </div>

            <button
              type="button"
              onClick={() => setRoute('gates')}
              className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-success-bg border border-success/30 text-success text-xs font-medium tabular-nums"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-success" />
              <span>
                {gatesPassed}/{gatesTotal}
              </span>
            </button>

            <button
              type="button"
              onClick={() => setLocale(locale === 'en' ? 'ar-EG' : 'en')}
              data-testid="locale-toggle"
              className="px-2 py-1 rounded bg-surface-2 border border-border-subtle hover:border-border-strong text-xs font-mono text-ink-primary"
            >
              {locale === 'en' ? 'AR' : 'EN'}
            </button>

            <select
              aria-label={t('settings_theme')}
              data-testid="theme-select"
              value={theme}
              onChange={(e) => setTheme(e.target.value as ThemeId)}
              className="px-2 py-1 rounded bg-surface-2 border border-border-subtle text-xs text-ink-primary focus:outline-none focus:border-primary"
            >
              {THEMES.map((th) => (
                <option key={th} value={th}>
                  {th}
                </option>
              ))}
            </select>
          </div>
        </header>

        <main className="flex-1 p-5 max-w-[1600px] w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
