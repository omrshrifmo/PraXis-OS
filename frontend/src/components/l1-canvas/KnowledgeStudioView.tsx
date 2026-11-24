import { useCallback, useEffect, useState } from 'react';
import { BookOpen, Plus, Search } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface KnowledgeItem {
  id: string;
  kind: string;
  title: string;
  content: string;
  tags: string;
}

export function KnowledgeStudioView() {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [query, setQuery] = useState('');
  const [queryMs, setQueryMs] = useState(0.24);
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [newTitle, setNewTitle] = useState('');
  const [newContent, setNewContent] = useState('');

  const searchItems = useCallback(async (q: string) => {
    try {
      const resp = await fetch(`/api/v4/knowledge?q=${encodeURIComponent(q)}&limit=30`);
      if (resp.ok) {
        const data = (await resp.json()) as { query_ms?: number; items?: KnowledgeItem[] };
        setQueryMs(data.query_ms ?? 0.24);
        setItems(data.items ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void searchItems(query);
  }, [query, searchItems]);

  async function saveEntry() {
    if (!newTitle.trim()) return;
    await fetch('/api/v4/knowledge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        kind: 'skill',
        title: newTitle.trim(),
        content: newContent.trim() || newTitle.trim(),
        tags: 'cockpit,fts5',
      }),
    });
    setNewTitle('');
    setNewContent('');
    void searchItems(query);
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <BookOpen size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l1_kb_heading')}</h1>
        </div>
        <span dir="ltr" className="px-2.5 py-1 rounded bg-success-bg text-success font-mono text-xs tabular-nums">
          FTS5: {queryMs.toFixed(3)}ms
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8 flex flex-col gap-3">
          <div className="relative flex items-center">
            <Search size={16} className="absolute start-3 text-ink-muted pointer-events-none" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={t('l1_kb_search_placeholder')}
              className="w-full ps-9 pe-4 py-2 rounded bg-surface-2 border border-border-subtle text-sm text-ink-primary focus:outline-none focus:border-primary"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {items.map((item) => (
              <article key={item.id} className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium text-sm text-ink-primary truncate">{item.title}</span>
                  <span dir="ltr" className="px-1.5 py-0.5 rounded bg-surface-3 font-mono text-[10px] text-primary">
                    {item.kind}
                  </span>
                </div>
                <p className="text-xs text-ink-secondary line-clamp-3">{item.content}</p>
              </article>
            ))}
          </div>
        </div>

        <section className="lg:col-span-4 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
          <input
            type="text"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="Title..."
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
          <textarea
            rows={5}
            value={newContent}
            onChange={(e) => setNewContent(e.target.value)}
            placeholder="Markdown specification or rule..."
            className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
          />
          <button
            type="button"
            onClick={() => void saveEntry()}
            className="flex items-center justify-center gap-1.5 px-4 py-2 rounded bg-primary text-on-primary text-xs font-medium"
          >
            <Plus size={14} />
            <span>{t('l1_kb_add_btn')}</span>
          </button>
        </section>
      </div>
    </div>
  );
}
