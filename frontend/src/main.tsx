import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles/tokens.css';
import { App } from './App';
import { aguiBus } from './types/bus';

if (typeof window !== 'undefined') {
  const isTauriOrigin =
    (window.location.protocol !== 'http:' && window.location.protocol !== 'https:') ||
    window.location.hostname.endsWith('tauri.localhost');
  const origFetch = window.fetch.bind(window);
  window.fetch = (input: RequestInfo | URL, init?: RequestInit) => {
    const urlStr = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url;
    const isApiCall = urlStr.startsWith('/api/') || urlStr.startsWith('http://127.0.0.1:8420/api/');
    const nextInit: RequestInit = { ...init };
    if (isApiCall) {
      nextInit.credentials = nextInit.credentials ?? 'include';
      try {
        const tok = window.localStorage.getItem('praxis_session_token');
        if (tok) {
          const hdrs = new Headers(nextInit.headers);
          if (!hdrs.has('Authorization')) {
            hdrs.set('Authorization', `Bearer ${tok}`);
          }
          nextInit.headers = hdrs;
        }
      } catch {
        // ignore storage errors
      }
    }
    if (isTauriOrigin && typeof input === 'string' && input.startsWith('/')) {
      return origFetch(`http://127.0.0.1:8420${input}`, nextInit);
    }
    return origFetch(input, nextInit);
  };
}

aguiBus.connect();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
