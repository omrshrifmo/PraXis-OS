import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles/tokens.css';
import { App } from './App';
import { aguiBus } from './types/bus';

if (typeof window !== 'undefined') {
  const isTauriOrigin =
    (window.location.protocol !== 'http:' && window.location.protocol !== 'https:') ||
    window.location.hostname.endsWith('tauri.localhost');
  if (isTauriOrigin) {
    const origFetch = window.fetch.bind(window);
    window.fetch = (input: RequestInfo | URL, init?: RequestInit) => {
      if (typeof input === 'string' && input.startsWith('/')) {
        return origFetch(`http://127.0.0.1:8420${input}`, init);
      }
      return origFetch(input, init);
    };
  }
}

aguiBus.connect();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
