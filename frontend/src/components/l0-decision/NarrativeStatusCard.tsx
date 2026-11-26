import { useEffect, useState } from 'react';
import { translate, type TranslationKey } from '../../lib/i18n';
import { useCockpitStore } from '../../store/useCockpitStore';

interface ClarifyingQuestion {
  id: number;
  question: string;
  status: string;
  answer?: string | null;
}

interface NarrativeProps {
  completed: string[];
  inProgress: string;
  upNext: string[];
}

export function NarrativeStatusCard({ completed, inProgress, upNext }: NarrativeProps) {
  const { locale } = useCockpitStore();
  const t = (k: TranslationKey) => translate(locale, k);
  const [questions, setQuestions] = useState<ClarifyingQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<number, string>>({});

  useEffect(() => {
    let active = true;
    async function poll() {
      try {
        const r = await fetch('/api/v4/questions');
        if (!r.ok || !active) return;
        const d = (await r.json()) as { questions?: ClarifyingQuestion[] };
        if (active && Array.isArray(d.questions)) {
          setQuestions(d.questions);
        }
      } catch {
        // Ignore transient offline errors
      }
    }
    void poll();
    const timer = setInterval(() => void poll(), 8000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  async function submitAnswer(id: number) {
    const ans = (answers[id] ?? '').trim();
    if (!ans) return;
    try {
      const r = await fetch(`/api/v4/questions/${id}/answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answer: ans }),
      });
      if (r.ok) {
        setQuestions((prev) => prev.filter((q) => q.id !== id));
      }
    } catch {
      // Ignore network errors
    }
  }

  return (
    <div className="rounded-lg border border-border-subtle bg-surface-1 p-4 flex flex-col gap-3" data-testid="narrative-status-card">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
        <div className="rounded bg-surface-2 p-3 border border-border-subtle">
          <div className="font-mono text-[10px] uppercase text-success mb-1">{t('narrative_completed')}</div>
          <div className="text-ink-primary">
            {completed.length > 0 ? completed.slice(-2).join(' · ') : '—'}
          </div>
        </div>
        <div className="rounded bg-surface-2 p-3 border border-primary/30">
          <div className="font-mono text-[10px] uppercase text-primary mb-1">{t('narrative_now')}</div>
          <div className="text-ink-primary font-medium">{inProgress || '—'}</div>
        </div>
        <div className="rounded bg-surface-2 p-3 border border-border-subtle">
          <div className="font-mono text-[10px] uppercase text-ink-muted mb-1">{t('narrative_next')}</div>
          <div className="text-ink-secondary">
            {upNext.length > 0 ? upNext.slice(0, 2).join(' · ') : '—'}
          </div>
        </div>
      </div>

      {questions.map((q) => (
        <div
          key={q.id}
          className="rounded border border-amber-500/40 bg-amber-500/10 p-3 flex flex-col sm:flex-row sm:items-center gap-2"
          data-testid={`question-banner-${q.id}`}
        >
          <div className="flex-1 text-xs">
            <span className="font-mono text-[10px] uppercase text-amber-400 me-2">
              {t('questions_pending_title')}
            </span>
            <span className="text-ink-primary">{q.question}</span>
          </div>
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={answers[q.id] ?? ''}
              onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
              placeholder={t('questions_answer_placeholder')}
              className="px-2.5 py-1 rounded bg-surface-1 border border-border-subtle text-xs text-ink-primary"
            />
            <button
              type="button"
              onClick={() => void submitAnswer(q.id)}
              className="px-2.5 py-1 rounded bg-primary text-canvas text-xs font-medium"
            >
              {t('questions_answer_btn')}
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
