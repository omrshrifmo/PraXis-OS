import { Excalidraw } from '@excalidraw/excalidraw';
import '@excalidraw/excalidraw/index.css';

interface WireframeIslandProps {
  onElementsChange?: (labels: string[]) => void;
}

export function WireframeIsland({ onElementsChange }: WireframeIslandProps) {
  return (
    <div className="w-full h-[380px] rounded border border-border-subtle overflow-hidden bg-surface-1" dir="ltr">
      <Excalidraw
        theme="dark"
        onChange={(elements) => {
          if (!onElementsChange) return;
          const texts = elements
            .filter((el) => el.type === 'text' && 'text' in el && typeof el.text === 'string')
            .map((el) => ('text' in el && typeof el.text === 'string' ? el.text.trim() : ''))
            .filter(Boolean);
          if (texts.length > 0) onElementsChange(texts);
        }}
      />
    </div>
  );
}

export default WireframeIsland;
