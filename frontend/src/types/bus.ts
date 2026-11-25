export type ZoomLevel = 'L0' | 'L1' | 'L2' | 'L3';
export type UIMode = 'focus' | 'pro';
export type ThemeId = 'onyx-dark' | 'slate-obsidian' | 'hc-terminal' | 'daylight-light';
export type AutonomyTier = 'guided' | 'balanced' | 'autopilot';

export type RouteId =
  | 'my-products'
  | 'companies'
  | 'product-workspace'
  | 'factory-floor'
  | 'projects'
  | 'architecture'
  | 'studio'
  | 'hardware'
  | 'workflows'
  | 'swarm'
  | 'tools'
  | 'bifrost'
  | 'integrations'
  | 'knowledge'
  | 'mind'
  | 'genesis'
  | 'aegis'
  | 'remote'
  | 'gates'
  | 'settings'
  | 'onboarding'
  | 'mobile-app';

export type AGUIEventMap = {
  'gate:start_approved': { missionId: string; autonomyLevel: AutonomyTier };
  'gate:ship_approved': { missionId: string; slsaLevel: number; provenanceHash: string };
  'gate:undo_requested': { missionId: string; restored: boolean };
  'gate:log_chunk': { gateId: number; line: string };
  'gate:status_changed': { gatesPassed: number; gatesTotal: number };
  'cpsat:drift_detected': { slackMinutes: number; suggestedWorkers: number };
  'cpsat:rebalanced': { workers: number; makespanMin: number };
  'tool:detected': { slotIndex: number; engineId: string };
  'tool:pinned': { slotIndex: number; engineId: string };
  'tool:enforcement_verified': { slotIndex: number; enforced: boolean };
  'tool:install_log': { toolId: string; line: string };
  'swarm:updated': { genomeId: string; action: string; status: string };
  'shell:zoom_changed': { level: ZoomLevel };
  'shell:mode_changed': { mode: UIMode };
  'shell:theme_changed': { theme: ThemeId };
  'shell:locale_changed': { locale: 'en' | 'ar-EG' };
  'telemetry:pulse': {
    ramMb: number;
    latencyMs: number;
    isrUs?: number;
    cpk?: number;
    gatesPassed: number;
    activeProvider?: string;
  };
};

type Listener<K extends keyof AGUIEventMap> = (payload: AGUIEventMap[K]) => void;

class AGUIEventBus {
  private listeners = new Map<keyof AGUIEventMap, Set<Listener<never>>>();
  private ws: WebSocket | null = null;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  on<K extends keyof AGUIEventMap>(event: K, fn: Listener<K>): () => void {
    const existing = this.listeners.get(event) ?? new Set<Listener<never>>();
    existing.add(fn as Listener<never>);
    this.listeners.set(event, existing);
    return () => {
      existing.delete(fn as Listener<never>);
    };
  }

  emit<K extends keyof AGUIEventMap>(event: K, payload: AGUIEventMap[K], remote = false): void {
    const set = this.listeners.get(event);
    if (set) {
      for (const listener of set) {
        (listener as Listener<K>)(payload);
      }
    }
    if (!remote && this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type: event, payload }));
    }
  }

  connect(): void {
    if (typeof window === 'undefined' || typeof WebSocket === 'undefined') return;
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }
    try {
      const isHttp = window.location.protocol === 'http:' || window.location.protocol === 'https:';
      const isTauri = !isHttp || window.location.hostname.endsWith('tauri.localhost');
      const proto = window.location.protocol === 'https:' && !isTauri ? 'wss:' : 'ws:';
      const host = isTauri ? '127.0.0.1:8420' : window.location.host || '127.0.0.1:8420';
      const sock = new WebSocket(`${proto}//${host}/ws/ag-ui`);
      sock.onmessage = (evt: MessageEvent<string>) => {
        try {
          const parsed = JSON.parse(evt.data) as { type?: string; payload?: unknown };
          if (parsed.type && parsed.type in KNOWN_EVENTS && parsed.payload) {
            this.emit(
              parsed.type as keyof AGUIEventMap,
              parsed.payload as AGUIEventMap[keyof AGUIEventMap],
              true,
            );
          }
        } catch {
          // Ignore non-JSON control messages
        }
      };
      sock.onclose = () => {
        this.ws = null;
        if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
        this.reconnectTimer = setTimeout(() => this.connect(), 4000);
      };
      this.ws = sock;
    } catch {
      // Fallback safely when WebSocket is offline (e.g., jsdom tests)
    }
  }
}

const KNOWN_EVENTS: Record<keyof AGUIEventMap, true> = {
  'gate:start_approved': true,
  'gate:ship_approved': true,
  'gate:undo_requested': true,
  'gate:log_chunk': true,
  'gate:status_changed': true,
  'cpsat:drift_detected': true,
  'cpsat:rebalanced': true,
  'tool:detected': true,
  'tool:pinned': true,
  'tool:enforcement_verified': true,
  'tool:install_log': true,
  'swarm:updated': true,
  'shell:zoom_changed': true,
  'shell:mode_changed': true,
  'shell:theme_changed': true,
  'shell:locale_changed': true,
  'telemetry:pulse': true,
};

export const aguiBus = new AGUIEventBus();
