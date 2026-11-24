import { useEffect, useRef } from 'react';
import mermaid from 'mermaid';

interface MermaidDiagramIslandProps {
  definition: string;
}

let initialized = false;

export function MermaidDiagramIsland({ definition }: MermaidDiagramIslandProps) {
  const hostRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!initialized) {
      mermaid.initialize({ startOnLoad: false, theme: 'dark', securityLevel: 'strict' });
      initialized = true;
    }
    const el = hostRef.current;
    if (!el) return;
    const renderId = `mmd_${Date.now()}`;
    void mermaid
      .render(renderId, definition)
      .then(({ svg }) => {
        if (hostRef.current) hostRef.current.innerHTML = svg;
      })
      .catch(() => {
        if (hostRef.current) hostRef.current.textContent = definition;
      });
  }, [definition]);

  return (
    <div
      ref={hostRef}
      dir="ltr"
      className="w-full overflow-x-auto bg-surface-1 border border-border-subtle rounded p-3 text-xs font-mono"
    />
  );
}

export default MermaidDiagramIsland;
