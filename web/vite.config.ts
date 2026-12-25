import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// The FastAPI app (di3.api.app) serves /api; locally: venv/bin/di3 serve, or uvicorn di3.api.app:app --port 8001
export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/api': process.env.API_URL || 'http://127.0.0.1:8001' } },
  preview: { proxy: { '/api': process.env.API_URL || 'http://127.0.0.1:8001' } },
  build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 600 },
});
