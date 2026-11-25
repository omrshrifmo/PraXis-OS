import { useEffect, useMemo, useState } from 'react';
import { ArrowRight, Search, X } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';
import type { RouteId } from '../../types/bus';

interface CommandAction {
  id: string;
  labelKey: TranslationKey;
  shortcut: string;
  route?: RouteId;
  action?: () => void;
}

export function CommandPalette() {
  const { locale, paletteOpen, setPaletteOpen, setRoute, setInspectorOpen } = useCockpitStore();
  const [query, setQuery] = useState('');
  const t = (k: TranslationKey) => translate(locale, k);

  const actions = useMemo<CommandAction[]>(
    () => [
      { id: 'r1', labelKey: 'nav_factory_floor', shortcut: '⌘1', route: 'factory-floor' },
      { id: 'r_proj', labelKey: 'nav_projects', shortcut: '⌘P', route: 'projects' },
      { id: 'r2', labelKey: 'nav_architecture', shortcut: '⌘2', route: 'architecture' },
      { id: 'r3', labelKey: 'nav_visual_studio', shortcut: '⌘3', route: 'studio' },
      { id: 'r4', labelKey: 'nav_hardware', shortcut: '⌘4', route: 'hardware' },
      { id: 'r5', labelKey: 'nav_workflows', shortcut: '⌘5', route: 'workflows' },
      { id: 'r_swarm', labelKey: 'nav_swarm', shortcut: '⌘A', route: 'swarm' },
      { id: 'r6', labelKey: 'nav_tool_hub', shortcut: '⌘6', route: 'tools' },
      { id: 'r_bifrost', labelKey: 'nav_bifrost', shortcut: '⌘B', route: 'bifrost' },
      { id: 'r_integ', labelKey: 'nav_integrations', shortcut: '⌘I', route: 'integrations' },
      { id: 'r7', labelKey: 'nav_knowledge', shortcut: '⌘7', route: 'knowledge' },
      { id: 'r_mind', labelKey: 'nav_mind', shortcut: '⌘M', route: 'mind' },
      { id: 'r_gen', labelKey: 'nav_genesis', shortcut: '⌘G', route: 'genesis' },
      { id: 'r_aeg', labelKey: 'nav_aegis', shortcut: '⌘E', route: 'aegis' },
      { id: 'r_rem', labelKey: 'nav_remote', shortcut: '⌘R', route: 'remote' },
      { id: 'r8', labelKey: 'nav_gates', shortcut: '⌘8', route: 'gates' },
      { id: 'onb', labelKey: 'nav_onboarding', shortcut: '⌘9', route: 'onboarding' },
      {
        id: 'pro',
        labelKey: 'l3_inspector_title',
        shortcut: '⌘⇧I',
        action: () => setInspectorOpen(true),
      },
    ],
    [setInspectorOpen],
  );

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteOpen(!paletteOpen);
      } else if ((e.metaKey || e.ctrlKey) && e.shiftKey && e.key.toLowerCase() === 'i') {
        e.preventDefault();
        setInspectorOpen(true);
      } else if (e.key === 'Escape' && paletteOpen) {
        setPaletteOpen(false);
      } else if ((e.metaKey || e.ctrlKey) && ['1', '2', '3', '4', '5', '6', '7', '8'].includes(e.key)) {
        const idx = Number(e.key) - 1;
        const target = actions[idx];
        if (target?.route) {
          e.preventDefault();
          setRoute(target.route);
        }
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [actions, paletteOpen, setInspectorOpen, setPaletteOpen, setRoute]);

  if (!paletteOpen) return null;

  const filtered = actions.filter((item) =>
    t(item.labelKey).toLowerCase().includes(query.trim().toLowerCase()),
  );

  return (
    <div
      className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-start justify-center pt-24 px-4"
      role="dialog"
      aria-modal="true"
      aria-label={t('cmd_title')}
    >
      <div className="w-full max-w-xl bg-surface-2 border border-border-strong rounded-lg overflow-hidden">
        <div className="flex items-center gap-2.5 px-4 py-3 border-b border-border-subtle">
          <Search size={16} className="text-primary shrink-0" />
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t('cmd_placeholder')}
            className="flex-1 bg-transparent text-sm text-ink-primary placeholder:text-ink-muted focus:outline-none"
          />
          <button
            type="button"
            onClick={() => setPaletteOpen(false)}
            className="text-ink-muted hover:text-ink-primary p-1"
            aria-label={t('cmd_close')}
          >
            <X size={16} />
          </button>
        </div>

        <div className="max-h-80 overflow-y-auto divide-y divide-border-subtle">
          {filtered.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => {
                if (item.route) setRoute(item.route);
                if (item.action) item.action();
                setPaletteOpen(false);
                setQuery('');
              }}
              className="w-full px-4 py-2.5 flex items-center justify-between hover:bg-surface-3 text-start transition-colors"
            >
              <span className="flex items-center gap-2 text-sm text-ink-primary">
                <ArrowRight size={14} className="text-primary" />
                <span>{t(item.labelKey)}</span>
              </span>
              <kbd dir="ltr" className="font-mono text-[11px] px-1.5 py-0.5 rounded bg-surface-1 border border-border-subtle text-ink-secondary">
                {item.shortcut}
              </kbd>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
