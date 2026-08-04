import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

/**
 * Vite build config for the React renderer.
 * Development: serves on 127.0.0.1:5173 (strict port)
 * Production: builds static assets into dist/renderer
 *             suitable for file:// loading without an HTTP server
 */
export default defineConfig(({ command }) => ({
  root: 'src/renderer',
  plugins: [react()],
  base: command === 'build' ? './' : '/',
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    open: false,
  },
  build: {
    outDir: '../../dist/renderer',
    emptyOutDir: true,
    sourcemap: false,
    rollupOptions: {
      input: 'src/renderer/index.html',
    },
  },
  envPrefix: 'VITE_',
}));
