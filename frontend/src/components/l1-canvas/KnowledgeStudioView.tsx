import { useCallback, useEffect, useState } from 'react';
import { BookOpen, Code2, FileCode2, Play, Plus, RefreshCw, Save, Search, Sparkles, Trash2 } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface KnowledgeItem {
  id: string;
  kind: string;
  title: string;
  content: string;
  tags: string;
}

interface NotebookCell {
  cell_type: 'code' | 'markdown';
  source: string;
  output?: string;
}

interface NotebookRecord {
  id: string;
  title: string;
  cells_json?: string;
  cells?: NotebookCell[];
  updated_at?: string;
}

interface EcosystemRecord {
  id: string;
  name: string;
  kind?: string;
  enabled?: boolean;
  config_json?: string;
  config?: Record<string, unknown>;
}

type StudioTab = 'vault' | 'notebooks' | 'interpreter' | 'skills';

export function KnowledgeStudioView() {
  const { locale, activeOrgId, activeBrandId } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [tab, setTab] = useState<StudioTab>('vault');

  // Vault FTS5 state
  const [query, setQuery] = useState('');
  const [queryMs, setQueryMs] = useState(0.24);
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [newTitle, setNewTitle] = useState('');
  const [newKind, setNewKind] = useState('skill');
  const [newContent, setNewContent] = useState('');

  // Notebooks state
  const [notebooks, setNotebooks] = useState<NotebookRecord[]>([]);
  const [selectedNbId, setSelectedNbId] = useState<string | null>(null);
  const [nbTitle, setNbTitle] = useState('');
  const [nbCode, setNbCode] = useState("print('PraXis Kernel WAL Ready')\nprint(sum(range(1, 11)))");
  const [nbImportRaw, setNbImportRaw] = useState('');
  const [nbOutput, setNbOutput] = useState<string>('');
  const [nbRunning, setNbRunning] = useState(false);

  // Code Interpreter state
  const [interpCode, setInterpCode] = useState(
    "import sqlite3, json\nprint(json.dumps({'sqlite': sqlite3.sqlite_version, 'ok': True}))"
  );
  const [interpResult, setInterpResult] = useState<{
    ok?: boolean;
    stdout?: string;
    stderr?: string;
    duration_ms?: number;
  } | null>(null);
  const [interpRunning, setInterpRunning] = useState(false);

  // Skills & Instructions state
  const [skills, setSkills] = useState<EcosystemRecord[]>([]);
  const [instructions, setInstructions] = useState<EcosystemRecord[]>([]);
  const [skillName, setSkillName] = useState('');
  const [skillBody, setSkillBody] = useState('');
  const [instrName, setInstrName] = useState('');
  const [instrBody, setInstrBody] = useState('');
  const [syncMessage, setSyncMessage] = useState('');

  const searchItems = useCallback(async (q: string) => {
    try {
      const qs = new URLSearchParams({ q, limit: '30' });
      if (activeOrgId) qs.set('org_id', activeOrgId);
      if (activeBrandId) qs.set('brand_id', activeBrandId);
      const resp = await fetch(`/api/v4/knowledge?${qs.toString()}`);
      if (resp.ok) {
        const data = (await resp.json()) as { query_ms?: number; items?: KnowledgeItem[] };
        setQueryMs(data.query_ms ?? 0.24);
        setItems(data.items ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, [activeOrgId, activeBrandId]);

  const loadNotebooks = useCallback(async () => {
    try {
      const resp = await fetch('/api/v4/notebooks');
      if (resp.ok) {
        const data = (await resp.json()) as { notebooks?: NotebookRecord[] };
        setNotebooks(data.notebooks ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  const loadSkillsAndInstructions = useCallback(async () => {
    try {
      const [sResp, iResp] = await Promise.all([fetch('/api/v4/skills'), fetch('/api/v4/instructions')]);
      if (sResp.ok) {
        const sData = (await sResp.json()) as { items?: EcosystemRecord[] };
        setSkills(sData.items ?? []);
      }
      if (iResp.ok) {
        const iData = (await iResp.json()) as { items?: EcosystemRecord[] };
        setInstructions(iData.items ?? []);
      }
    } catch {
      // Ignore offline errors
    }
  }, []);

  useEffect(() => {
    void searchItems(query);
  }, [query, searchItems]);

  useEffect(() => {
    if (tab === 'notebooks') void loadNotebooks();
    if (tab === 'skills') void loadSkillsAndInstructions();
  }, [tab, loadNotebooks, loadSkillsAndInstructions]);

  async function saveEntry() {
    if (!newTitle.trim()) return;
    if (editingId) {
      await fetch(`/api/v4/knowledge/${encodeURIComponent(editingId)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          kind: newKind,
          title: newTitle.trim(),
          content: newContent.trim() || newTitle.trim(),
          tags: 'cockpit,fts5',
        }),
      });
    } else {
      await fetch('/api/v4/knowledge', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          kind: newKind,
          title: newTitle.trim(),
          content: newContent.trim() || newTitle.trim(),
          tags: 'cockpit,fts5',
        }),
      });
    }
    setEditingId(null);
    setNewTitle('');
    setNewContent('');
    void searchItems(query);
  }

  async function deleteEntry(id: string) {
    await fetch(`/api/v4/knowledge/${encodeURIComponent(id)}`, { method: 'DELETE' });
    if (editingId === id) {
      setEditingId(null);
      setNewTitle('');
      setNewContent('');
    }
    void searchItems(query);
  }

  async function createNotebook() {
    if (nbImportRaw.trim()) {
      try {
        const parsed = JSON.parse(nbImportRaw) as Record<string, unknown>;
        await fetch('/api/v4/notebooks', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            title: nbTitle.trim() || 'Imported .ipynb',
            ipynb: parsed,
          }),
        });
        setNbImportRaw('');
        setNbTitle('');
        await loadNotebooks();
        return;
      } catch {
        setNbOutput('Invalid .ipynb JSON payload');
        return;
      }
    }
    if (!nbTitle.trim()) return;
    await fetch('/api/v4/notebooks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: nbTitle.trim(),
        cells: [{ cell_type: 'code', source: nbCode }],
      }),
    });
    setNbTitle('');
    await loadNotebooks();
  }

  async function runNotebook(id: string) {
    setNbRunning(true);
    setNbOutput('');
    try {
      const resp = await fetch(`/api/v4/notebooks/${encodeURIComponent(id)}/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      });
      const data = await resp.json();
      setNbOutput(JSON.stringify(data, null, 2));
      await loadNotebooks();
    } finally {
      setNbRunning(false);
    }
  }

  async function deleteNotebook(id: string) {
    await fetch(`/api/v4/notebooks/${encodeURIComponent(id)}`, { method: 'DELETE' });
    if (selectedNbId === id) setSelectedNbId(null);
    await loadNotebooks();
  }

  async function runInterpreter() {
    setInterpRunning(true);
    try {
      const resp = await fetch('/api/v4/interpreter/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: interpCode }),
      });
      const data = (await resp.json()) as {
        ok?: boolean;
        stdout?: string;
        stderr?: string;
        duration_ms?: number;
      };
      setInterpResult(data);
    } finally {
      setInterpRunning(false);
    }
  }

  async function addSkill() {
    if (!skillName.trim()) return;
    await fetch('/api/v4/skills', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: skillName.trim(),
        kind: 'skill',
        enabled: true,
        config: { summary: skillBody.trim() || skillName.trim() },
      }),
    });
    setSkillName('');
    setSkillBody('');
    await loadSkillsAndInstructions();
  }

  async function addInstruction() {
    if (!instrName.trim()) return;
    await fetch('/api/v4/instructions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: instrName.trim(),
        kind: 'instruction',
        enabled: true,
        config: { content: instrBody.trim() || instrName.trim() },
      }),
    });
    setInstrName('');
    setInstrBody('');
    await loadSkillsAndInstructions();
  }

  async function deleteEco(kind: 'skills' | 'instructions', id: string) {
    await fetch(`/api/v4/${kind}/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadSkillsAndInstructions();
  }

  async function syncSkills() {
    const resp = await fetch('/api/v4/skills/sync', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    if (resp.ok) {
      const data = (await resp.json()) as { synced?: number; dir?: string };
      setSyncMessage(`Synced ${data.synced ?? 0} skills`);
    }
  }

  const tabs: { id: StudioTab; label: string; icon: typeof BookOpen }[] = [
    { id: 'vault', label: t('l1_kb_heading'), icon: BookOpen },
    { id: 'notebooks', label: 'Jupyter (.ipynb)', icon: FileCode2 },
    { id: 'interpreter', label: 'Code Interpreter', icon: Code2 },
    { id: 'skills', label: 'Skills & Instructions', icon: Sparkles },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-subtle pb-4">
        <div className="flex items-center gap-2.5">
          <BookOpen size={20} className="text-primary" />
          <h1 className="font-display-header text-2xl text-ink-primary">{t('l1_kb_heading')}</h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {tabs.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setTab(item.id)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium border ${
                  active
                    ? 'bg-primary text-on-primary border-primary'
                    : 'bg-surface-2 text-ink-secondary border-border-subtle hover:text-ink-primary'
                }`}
              >
                <Icon size={14} />
                <span>{item.label}</span>
              </button>
            );
          })}
          <span dir="ltr" className="px-2.5 py-1 rounded bg-success-bg text-success font-mono text-xs tabular-nums">
            FTS5: {queryMs.toFixed(3)}ms
          </span>
        </div>
      </div>

      {tab === 'vault' && (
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
                <article
                  key={item.id}
                  className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium text-sm text-ink-primary truncate">{item.title}</span>
                    <div className="flex items-center gap-1.5">
                      <span dir="ltr" className="px-1.5 py-0.5 rounded bg-surface-3 font-mono text-[10px] text-primary">
                        {item.kind}
                      </span>
                      <button
                        type="button"
                        onClick={() => {
                          setEditingId(item.id);
                          setNewTitle(item.title);
                          setNewKind(item.kind || 'skill');
                          setNewContent(item.content);
                        }}
                        className="px-1.5 py-0.5 rounded bg-surface-3 text-[10px] font-mono text-ink-secondary hover:text-ink-primary"
                      >
                        EDIT
                      </button>
                      <button
                        type="button"
                        aria-label={`Delete ${item.title}`}
                        onClick={() => void deleteEntry(item.id)}
                        className="p-1 rounded hover:bg-danger-bg text-ink-muted hover:text-danger"
                      >
                        <Trash2 size={12} />
                      </button>
                    </div>
                  </div>
                  <p className="text-xs text-ink-secondary line-clamp-3">{item.content}</p>
                </article>
              ))}
            </div>
          </div>

          <section className="lg:col-span-4 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs uppercase text-ink-muted">
                {editingId ? 'Edit Vault Entry' : 'New Vault Entry'}
              </span>
              {editingId && (
                <button
                  type="button"
                  onClick={() => {
                    setEditingId(null);
                    setNewTitle('');
                    setNewContent('');
                  }}
                  className="font-mono text-[11px] text-ink-muted hover:text-ink-primary"
                >
                  Cancel
                </button>
              )}
            </div>
            <select
              value={newKind}
              onChange={(e) => setNewKind(e.target.value)}
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            >
              <option value="skill">skill</option>
              <option value="architecture">architecture</option>
              <option value="incident">incident</option>
              <option value="spec">spec</option>
            </select>
            <input
              type="text"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              placeholder="Knowledge entry title"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <textarea
              rows={5}
              value={newContent}
              onChange={(e) => setNewContent(e.target.value)}
              placeholder="Markdown, command recipe, or invariant"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <button
              type="button"
              onClick={() => void saveEntry()}
              className="flex items-center justify-center gap-1.5 py-2 rounded bg-primary text-on-primary text-xs font-medium"
            >
              {editingId ? <Save size={14} /> : <Plus size={14} />}
              <span>{editingId ? 'Update Entry' : t('l1_kb_add_btn')}</span>
            </button>
          </section>
        </div>
      )}

      {tab === 'notebooks' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          <div className="lg:col-span-7 flex flex-col gap-3">
            {notebooks.map((nb) => {
              const cells: NotebookCell[] = nb.cells ?? (nb.cells_json ? JSON.parse(nb.cells_json) : []);
              return (
                <div
                  key={nb.id}
                  className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-2"
                >
                  <div className="flex items-center justify-between gap-2">
                    <button
                      type="button"
                      onClick={() => setSelectedNbId(nb.id === selectedNbId ? null : nb.id)}
                      className="font-medium text-sm text-ink-primary text-start"
                    >
                      {nb.title}
                    </button>
                    <div className="flex items-center gap-2">
                      <span dir="ltr" className="font-mono text-[11px] text-ink-muted">
                        {cells.length} cells
                      </span>
                      <button
                        type="button"
                        disabled={nbRunning}
                        onClick={() => void runNotebook(nb.id)}
                        className="flex items-center gap-1 px-2.5 py-1 rounded bg-success text-on-primary text-[11px] font-medium disabled:opacity-50"
                      >
                        <Play size={12} />
                        <span>Run</span>
                      </button>
                      <button
                        type="button"
                        aria-label={`Delete notebook ${nb.title}`}
                        onClick={() => void deleteNotebook(nb.id)}
                        className="p-1 rounded hover:bg-danger-bg text-ink-muted hover:text-danger"
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>
                  </div>
                  {(selectedNbId === nb.id || cells.length > 0) && (
                    <div className="flex flex-col gap-1.5">
                      {cells.slice(0, 4).map((cell, idx) => (
                        <pre
                          key={idx}
                          dir="ltr"
                          className="p-2 rounded bg-surface-1 font-mono text-[11px] text-ink-secondary overflow-x-auto"
                        >
                          [{cell.cell_type}] {cell.source}
                        </pre>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
            {nbOutput && (
              <pre
                dir="ltr"
                className="p-3 rounded-lg bg-surface-1 border border-border-subtle font-mono text-xs text-success overflow-x-auto"
              >
                {nbOutput}
              </pre>
            )}
          </div>

          <section className="lg:col-span-5 bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
            <span className="font-mono text-xs uppercase text-ink-muted">Create or Import .ipynb</span>
            <input
              type="text"
              value={nbTitle}
              onChange={(e) => setNbTitle(e.target.value)}
              placeholder="Notebook title"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle text-sm text-ink-primary"
            />
            <textarea
              rows={4}
              dir="ltr"
              value={nbCode}
              onChange={(e) => setNbCode(e.target.value)}
              placeholder="Initial Python cell code"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <textarea
              rows={3}
              dir="ltr"
              value={nbImportRaw}
              onChange={(e) => setNbImportRaw(e.target.value)}
              placeholder="Optional: Paste raw .ipynb JSON to import"
              className="px-3 py-2 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
            />
            <button
              type="button"
              onClick={() => void createNotebook()}
              className="flex items-center justify-center gap-1.5 py-2 rounded bg-primary text-on-primary text-xs font-medium"
            >
              <Plus size={14} />
              <span>Save Notebook</span>
            </button>
          </section>
        </div>
      )}

      {tab === 'interpreter' && (
        <div className="flex flex-col gap-3 bg-surface-2 border border-border-subtle rounded-lg p-4">
          <div className="flex items-center justify-between">
            <span className="font-mono text-xs uppercase text-ink-muted">
              Sandboxed Python Interpreter (cgroups / timeout-guarded)
            </span>
            <button
              type="button"
              disabled={interpRunning}
              onClick={() => void runInterpreter()}
              className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-success text-on-primary text-xs font-medium disabled:opacity-50"
            >
              <Play size={14} />
              <span>{interpRunning ? 'Executing...' : 'Execute Python'}</span>
            </button>
          </div>
          <textarea
            rows={8}
            dir="ltr"
            value={interpCode}
            onChange={(e) => setInterpCode(e.target.value)}
            className="w-full p-3 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary"
          />
          {interpResult && (
            <div dir="ltr" className="p-3 rounded bg-surface-1 border border-border-subtle font-mono text-xs flex flex-col gap-1">
              <div className={interpResult.ok ? 'text-success' : 'text-danger'}>
                status={interpResult.ok ? 'OK' : 'ERROR'} · {interpResult.duration_ms ?? 0}ms
              </div>
              {interpResult.stdout && <pre className="text-ink-primary whitespace-pre-wrap">{interpResult.stdout}</pre>}
              {interpResult.stderr && <pre className="text-danger whitespace-pre-wrap">{interpResult.stderr}</pre>}
            </div>
          )}
        </div>
      )}

      {tab === 'skills' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <h2 className="font-medium text-sm text-ink-primary">Agent Skills ({skills.length})</h2>
              <button
                type="button"
                onClick={() => void syncSkills()}
                className="flex items-center gap-1 px-2.5 py-1 rounded bg-surface-3 text-xs text-ink-primary"
              >
                <RefreshCw size={12} />
                <span>Sync to Hermes</span>
              </button>
            </div>
            {syncMessage && <div className="font-mono text-[11px] text-success">{syncMessage}</div>}
            <div className="flex gap-2">
              <input
                type="text"
                value={skillName}
                onChange={(e) => setSkillName(e.target.value)}
                placeholder="Skill name (e.g. z3-audit)"
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <input
                type="text"
                value={skillBody}
                onChange={(e) => setSkillBody(e.target.value)}
                placeholder="Skill summary"
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void addSkill()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                Add
              </button>
            </div>
            <div className="flex flex-col gap-2">
              {skills.map((s) => (
                <div key={s.id} className="flex items-center justify-between p-2.5 rounded bg-surface-1 border border-border-subtle">
                  <div className="text-xs text-ink-primary font-medium">{s.name}</div>
                  <button
                    type="button"
                    aria-label={`Delete skill ${s.name}`}
                    onClick={() => void deleteEco('skills', s.id)}
                    className="p-1 text-ink-muted hover:text-danger"
                  >
                    <Trash2 size={13} />
                  </button>
                </div>
              ))}
            </div>
          </section>

          <section className="bg-surface-2 border border-border-subtle rounded-lg p-4 flex flex-col gap-3">
            <h2 className="font-medium text-sm text-ink-primary">System Instructions ({instructions.length})</h2>
            <div className="flex gap-2">
              <input
                type="text"
                value={instrName}
                onChange={(e) => setInstrName(e.target.value)}
                placeholder="Instruction rule title"
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <input
                type="text"
                value={instrBody}
                onChange={(e) => setInstrBody(e.target.value)}
                placeholder="Rule directive"
                className="flex-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
              />
              <button
                type="button"
                onClick={() => void addInstruction()}
                className="px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium"
              >
                Add
              </button>
            </div>
            <div className="flex flex-col gap-2">
              {instructions.map((ins) => (
                <div key={ins.id} className="flex items-center justify-between p-2.5 rounded bg-surface-1 border border-border-subtle">
                  <div className="text-xs text-ink-primary font-medium">{ins.name}</div>
                  <button
                    type="button"
                    aria-label={`Delete instruction ${ins.name}`}
                    onClick={() => void deleteEco('instructions', ins.id)}
                    className="p-1 text-ink-muted hover:text-danger"
                  >
                    <Trash2 size={13} />
                  </button>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
