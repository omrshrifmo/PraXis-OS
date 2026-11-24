import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

/** Strip upstream Excalidraw bundled Firebase config so built assets remain air-gap clean for gitleaks. */
function stripThirdPartyFirebasePlugin(): Plugin {
  const re = /VITE_APP_FIREBASE_CONFIG:\s*['"]\{[^}]*excalidraw[^}]*\}['"]/g;
  return {
    name: 'praxis-strip-excalidraw-firebase',
    renderChunk(code) {
      if (!code.includes('excalidraw-room-persistence') && !code.includes('excalidraw-oss-dev')) {
        return null;
      }
      return {
        code: code.replace(re, 'VITE_APP_FIREBASE_CONFIG:"{}"'),
        map: null,
      };
    },
  };
}

export default defineConfig({
  plugins: [react(), stripThirdPartyFirebasePlugin()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8420',
      '/ws': {
        target: 'ws://127.0.0.1:8420',
        ws: true,
      },
      '/workspaces': 'http://127.0.0.1:8420',
      '/mobile': 'http://127.0.0.1:8420',
      '/download': 'http://127.0.0.1:8420',
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        manualChunks: {
          'island-xyflow': ['@xyflow/react'],
          'island-echarts': ['echarts'],
          'island-mermaid': ['mermaid'],
          'island-excalidraw': ['@excalidraw/excalidraw'],
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
  },
});
