import { useCallback, useEffect, useState } from 'react';
import { Code2, ExternalLink, FileCode2, GitCompare, RotateCcw, Save } from 'lucide-react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface CodeDiffDrawerProps {
  projectId: string;
  onUndo?: () => void;
}

export default function CodeDiffDrawer({ projectId, onUndo }: CodeDiffDrawerProps) {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [files, setFiles] = useState<string[]>([]);
  const [activeFile, setActiveFile] = useState<string>('');
  const [content, setContent] = useState<string>('');
  const [diffText, setDiffText] = useState<string>('');
  const [viewMode, setViewMode] = useState<'unified' | 'split'>('unified');
  const [statusMsg, setStatusMsg] = useState<string>('');
  const [saving, setSaving] = useState(false);

  const loadFilesAndDiff = useCallback(async () => {
    try {
      const [fResp, dResp] = await Promise.all([
        fetch(`/api/v4/projects/${encodeURIComponent(projectId)}/files`),
        fetch(`/api/v4/projects/${encodeURIComponent(projectId)}/diff`),
      ]);
      if (fResp.ok) {
        const fData = (await fResp.json()) as { files?: string[] };
        const list = fData.files ?? [];
        setFiles(list);
        if (!activeFile && list.length > 0) {
          setActiveFile(list[0]);
        }
      }
      if (dResp.ok) {
        const dData = (await dResp.json()) as { diff?: string };
        setDiffText(dData.diff ?? '');
      }
    } catch {
      // ignore offline
    }
  }, [projectId, activeFile]);

  useEffect(() => {
    void loadFilesAndDiff();
  }, [loadFilesAndDiff]);

  useEffect(() => {
    if (!activeFile) return;
    let active = true;
    void fetch(`/api/v4/projects/${encodeURIComponent(projectId)}/file?path=${encodeURIComponent(activeFile)}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { content?: string } | null) => {
        if (active && d && typeof d.content === 'string') {
          setContent(d.content);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [projectId, activeFile]);

  async function saveFile() {
    if (!activeFile) return;
    setSaving(true);
    setStatusMsg('');
    try {
      const resp = await fetch(`/api/v4/projects/${encodeURIComponent(projectId)}/file`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: activeFile, content }),
      });
      const data = (await resp.json()) as { status?: string; bytes?: number; error?: string };
      setStatusMsg(resp.ok ? `Saved ${activeFile} (${data.bytes ?? 0} B)` : data.error || 'Save failed');
      await loadFilesAndDiff();
    } finally {
      setSaving(false);
    }
  }

  async function openInZed() {
    try {
      await fetch('/api/v4/ide/handoff', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ide: 'zed', file_path: activeFile }),
      });
      setStatusMsg('Opened in Zed');
    } catch {
      setStatusMsg('Zed handoff failed');
    }
  }

  return (
    <section
      data-testid="code-diff-drawer"
      className="p-4 rounded-lg bg-surface-2 border border-border-subtle flex flex-col gap-3"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 font-mono text-xs uppercase text-ink-muted">
          <Code2 size={14} className="text-primary" />
          <span>{t('code_diff_tab')}</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={saving || !activeFile}
            onClick={() => void saveFile()}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-xs font-medium disabled:opacity-50"
          >
            <Save size={13} />
            <span>{t('code_save_btn')}</span>
          </button>
          {onUndo && (
            <button
              type="button"
              onClick={onUndo}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            >
              <RotateCcw size={13} />
              <span>{t('code_undo_btn')}</span>
            </button>
          )}
          <button
            type="button"
            onClick={() => void openInZed()}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded bg-surface-1 border border-border-subtle text-xs text-primary"
          >
            <ExternalLink size={13} />
            <span>{t('code_open_zed')}</span>
          </button>
        </div>
      </div>

      {statusMsg && (
        <div className="font-mono text-[11px] text-success" dir="ltr">
          {statusMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div className="lg:col-span-3 max-h-72 overflow-y-auto rounded bg-surface-1 border border-border-subtle p-2 flex flex-col gap-1">
          {files.length === 0 ? (
            <div className="text-[11px] text-ink-muted p-1">No workspace files</div>
          ) : (
            files.map((f) => (
              <button
                key={f}
                type="button"
                dir="ltr"
                onClick={() => setActiveFile(f)}
                className={`text-start px-2 py-1 rounded font-mono text-[11px] flex items-center gap-1.5 truncate ${
                  activeFile === f ? 'bg-primary-soft text-primary' : 'text-ink-secondary hover:bg-surface-2'
                }`}
              >
                <FileCode2 size={12} className="shrink-0" />
                <span className="truncate">{f}</span>
              </button>
            ))
          )}
        </div>

        <div className="lg:col-span-5 flex flex-col gap-1">
          <div className="font-mono text-[10px] text-ink-muted" dir="ltr">
            {activeFile || 'Select a file'}
          </div>
          <textarea
            dir="ltr"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={12}
            spellCheck={false}
            className="w-full p-2.5 rounded bg-surface-1 border border-border-subtle font-mono text-xs text-ink-primary focus:outline-none focus:border-primary"
          />
        </div>

        <div className="lg:col-span-4 flex flex-col gap-1">
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1 font-mono text-[10px] text-ink-muted uppercase">
              <GitCompare size={12} />
              Diff ({viewMode})
            </span>
            <button
              type="button"
              onClick={() => setViewMode((m) => (m === 'unified' ? 'split' : 'unified'))}
              className="font-mono text-[10px] text-primary hover:underline"
            >
              {viewMode === 'unified' ? 'Split' : 'Unified'}
            </button>
          </div>
          <pre
            dir="ltr"
            className="h-[244px] overflow-auto p-2.5 rounded bg-surface-1 border border-border-subtle font-mono text-[11px] text-ink-secondary whitespace-pre-wrap"
          >
            {diffText || 'No uncommitted diff hunks on branch.'}
          </pre>
        </div>
      </div>
    </section>
  );
}
