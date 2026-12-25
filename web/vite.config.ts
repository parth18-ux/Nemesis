import react from '@vitejs/plugin-react';
import { defineConfig, type Plugin } from 'vite';

// The FastAPI app (di3.api.app) serves /api; locally: venv/bin/di3 serve, or uvicorn di3.api.app:app --port 8001
// Only in the production page: the dev server needs inline scripts for hot reload.
const csp: Plugin = {
  name: 'csp', apply: 'build',
  transformIndexHtml: () => [{ tag: 'meta', injectTo: 'head-prepend', attrs: { 'http-equiv': 'Content-Security-Policy',
    content: "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'" } }],
};

export default defineConfig({
  plugins: [react(), csp],
  server: { proxy: { '/api': process.env.API_URL || 'http://127.0.0.1:8001' } },
  preview: { proxy: { '/api': process.env.API_URL || 'http://127.0.0.1:8001' } },
  build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 600 },
});
