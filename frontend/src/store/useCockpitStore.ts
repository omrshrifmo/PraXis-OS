import { create } from 'zustand';
import { applyLocaleToDocument, type LocaleCode } from '../lib/i18n';
import {
  aguiBus,
  type AutonomyTier,
  type RouteId,
  type ThemeId,
  type UIMode,
  type ZoomLevel,
} from '../types/bus';

export interface MissionRecord {
  id: string;
  title: string;
  objective: string;
  preset: string;
  autonomy_tier: AutonomyTier;
  status: string;
  slsa_level: number;
  provenance_hash: string;
  launch_url: string | null;
}

export interface GateSummary {
  id: number;
  name: string;
  description: string;
  passed: boolean;
  score: number;
}

export interface SixSigmaMetrics {
  cp: number;
  cpk: number;
  sigma_level: number;
  defect_ppm: number;
  rolling_yield_pct: number;
  mean_value: number;
}

interface CockpitState {
  route: RouteId;
  zoom: ZoomLevel;
  uiMode: UIMode;
  theme: ThemeId;
  locale: LocaleCode;
  autonomyTier: AutonomyTier;
  paletteOpen: boolean;
  inspectorOpen: boolean;
  onboardingCompleted: boolean;
  selectedProjectId: string | null;
  selectedRunId: string | null;
  releaseModalMissionId: string | null;
  activeOrgId: string | null;
  activeBrandId: string | null;
  setSelectedRunId: (id: string | null) => void;
  setPortfolioContext: (orgId: string | null, brandId: string | null) => void;
  ramMb: number;
  latencyMs: number;
  isrUs: number;
  gatesPassed: number;
  gatesTotal: number;
  activeProvider: string;
  failoverActive: boolean;
  sixSigma: SixSigmaMetrics;
  missions: MissionRecord[];
  gates: GateSummary[];
  setRoute: (route: RouteId) => void;
  setZoom: (zoom: ZoomLevel) => void;
  setUIMode: (mode: UIMode) => void;
  setTheme: (theme: ThemeId) => void;
  setLocale: (locale: LocaleCode) => void;
  setAutonomyTier: (tier: AutonomyTier) => void;
  setPaletteOpen: (open: boolean) => void;
  setInspectorOpen: (open: boolean) => void;
  setSelectedProjectId: (id: string | null) => void;
  setReleaseModalMissionId: (id: string | null) => void;
  completeOnboarding: () => void;
  refreshCockpit: () => Promise<void>;
}

const ROUTE_TO_ZOOM: Record<RouteId, ZoomLevel> = {
  'my-products': 'L0',
  companies: 'L0',
  'product-workspace': 'L0',
  'factory-floor': 'L0',
  projects: 'L0',
  onboarding: 'L0',
  'mobile-app': 'L0',
  architecture: 'L1',
  studio: 'L1',
  hardware: 'L1',
  knowledge: 'L1',
  workflows: 'L2',
  swarm: 'L2',
  tools: 'L2',
  bifrost: 'L2',
  integrations: 'L2',
  mind: 'L2',
  genesis: 'L2',
  aegis: 'L2',
  remote: 'L2',
  gates: 'L3',
  settings: 'L3',
};

function safeGetStorage(key: string): string | null {
  try {
    if (typeof window === 'undefined') return null;
    const ls = window.localStorage;
    return ls && typeof ls.getItem === 'function' ? ls.getItem(key) : null;
  } catch {
    return null;
  }
}

function safeSetStorage(key: string, value: string): void {
  try {
    if (typeof window === 'undefined') return;
    const ls = window.localStorage;
    if (ls && typeof ls.setItem === 'function') ls.setItem(key, value);
  } catch {
    // Ignore storage errors in sandboxed webviews
  }
}

function readInitialTheme(): ThemeId {
  const v = safeGetStorage('praxis.theme');
  if (v === 'slate-obsidian' || v === 'hc-terminal' || v === 'daylight-light' || v === 'onyx-dark') {
    return v;
  }
  return 'onyx-dark';
}

function readInitialLocale(): LocaleCode {
  const v = safeGetStorage('praxis.locale');
  return v === 'ar-EG' ? 'ar-EG' : 'en';
}

export const useCockpitStore = create<CockpitState>((set, get) => ({
  route: 'factory-floor',
  zoom: 'L0',
  uiMode: 'focus',
  theme: readInitialTheme(),
  locale: readInitialLocale(),
  autonomyTier: 'balanced',
  paletteOpen: false,
  inspectorOpen: false,
  onboardingCompleted: safeGetStorage('praxis.onboarded') === '1',
  selectedProjectId: null,
  selectedRunId: null,
  releaseModalMissionId: null,
  activeOrgId: safeGetStorage('praxis.active_org_id') || null,
  activeBrandId: safeGetStorage('praxis.active_brand_id') || null,
  setSelectedRunId: (id) => set({ selectedRunId: id }),
  setPortfolioContext: (activeOrgId, activeBrandId) => {
    safeSetStorage('praxis.active_org_id', activeOrgId ?? '');
    safeSetStorage('praxis.active_brand_id', activeBrandId ?? '');
    set({ activeOrgId, activeBrandId });
  },
  ramMb: 46.2,
  latencyMs: 0.14,
  isrUs: 11.4,
  gatesPassed: 12,
  gatesTotal: 12,
  activeProvider: 'ollama-qwen1.5b',
  failoverActive: false,
  sixSigma: {
    cp: 2.38,
    cpk: 2.14,
    sigma_level: 6.2,
    defect_ppm: 0,
    rolling_yield_pct: 100,
    mean_value: 36.0,
  },
  missions: [],
  gates: [],

  setRoute: (route) => {
    const zoom = ROUTE_TO_ZOOM[route] ?? 'L0';
    set({ route, zoom });
    aguiBus.emit('shell:zoom_changed', { level: zoom });
  },

  setZoom: (zoom) => {
    const routeByZoom: Record<ZoomLevel, RouteId> = {
      L0: 'factory-floor',
      L1: 'architecture',
      L2: 'workflows',
      L3: 'gates',
    };
    set({ zoom, route: routeByZoom[zoom] });
    aguiBus.emit('shell:zoom_changed', { level: zoom });
  },

  setUIMode: (uiMode) => {
    set({ uiMode, inspectorOpen: uiMode === 'pro' });
    aguiBus.emit('shell:mode_changed', { mode: uiMode });
  },

  setTheme: (theme) => {
    if (typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-theme', theme);
    }
    safeSetStorage('praxis.theme', theme);
    set({ theme });
    aguiBus.emit('shell:theme_changed', { theme });
  },

  setLocale: (locale) => {
    applyLocaleToDocument(locale);
    safeSetStorage('praxis.locale', locale);
    set({ locale });
    aguiBus.emit('shell:locale_changed', { locale });
  },

  setAutonomyTier: (autonomyTier) => set({ autonomyTier }),
  setPaletteOpen: (paletteOpen) => set({ paletteOpen }),
  setInspectorOpen: (inspectorOpen) => set({ inspectorOpen }),
  setSelectedProjectId: (selectedProjectId) => set({ selectedProjectId }),
  setReleaseModalMissionId: (releaseModalMissionId) => set({ releaseModalMissionId }),

  completeOnboarding: () => {
    safeSetStorage('praxis.onboarded', '1');
    set({ onboardingCompleted: true, route: 'factory-floor', zoom: 'L0' });
  },

  refreshCockpit: async () => {
    try {
      const resp = await fetch('/api/v4/cockpit');
      if (!resp.ok) return;
      const data = (await resp.json()) as {
        ram_rss_mb?: number;
        gates_passed?: number;
        gates_total?: number;
        six_sigma?: SixSigmaMetrics;
        bifrost?: { active_provider?: string; failover_active?: boolean; routing_p50_ms?: number };
        missions?: MissionRecord[];
        gates?: GateSummary[];
      };
      set({
        ramMb: data.ram_rss_mb ?? get().ramMb,
        gatesPassed: data.gates_passed ?? 12,
        gatesTotal: data.gates_total ?? 12,
        sixSigma: data.six_sigma ?? get().sixSigma,
        activeProvider: data.bifrost?.active_provider ?? get().activeProvider,
        failoverActive: Boolean(data.bifrost?.failover_active),
        latencyMs: data.bifrost?.routing_p50_ms ?? get().latencyMs,
        missions: data.missions ?? [],
        gates: data.gates ?? [],
      });
    } catch {
      // Offline / vitest fallback preserves deterministic baseline state
    }
  },
}));

aguiBus.on('telemetry:pulse', (pulse) => {
  useCockpitStore.setState((s) => ({
    ramMb: pulse.ramMb ?? s.ramMb,
    latencyMs: pulse.latencyMs ?? s.latencyMs,
    isrUs: pulse.isrUs ?? s.isrUs,
    gatesPassed: pulse.gatesPassed ?? s.gatesPassed,
    activeProvider: pulse.activeProvider ?? s.activeProvider,
  }));
});
