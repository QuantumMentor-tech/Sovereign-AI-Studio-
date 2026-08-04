import { builtinModules } from 'node:module';
import { defineConfig } from 'vite';

/**
 * Vite build config for the Electron main process.
 * Output: dist/main/main.js (ESM)
 * Externalises Electron and all Node built-ins.
 */
export default defineConfig({
  build: {
    lib: {
      entry: 'src/main/main.ts',
      formats: ['es'],
      fileName: () => 'main.js',
    },
    outDir: 'dist/main',
    emptyOutDir: true,
    target: 'node24',
    sourcemap: false,
    minify: false,
    rollupOptions: {
      external: [
        'electron',
        'node:electron',
        ...builtinModules,
        ...builtinModules.map((m) => `node:${m}`),
      ],
    },
  },
  resolve: {
    conditions: ['node'],
  },
});
