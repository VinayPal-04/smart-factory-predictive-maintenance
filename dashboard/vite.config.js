import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Forward /api/* calls to the FastAPI backend
      '/api': {
        target: 'http://localhost:8000',
        rewrite: path => path.replace(/^\/api/, ''),
      },
      // Forward WebSocket /ws/* to the backend
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
});
