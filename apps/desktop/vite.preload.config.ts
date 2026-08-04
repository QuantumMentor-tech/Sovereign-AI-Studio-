import { builtinModules } from 'node:module';
import { defineConfig } from 'vite';

/**
 * Vite build config for the Electron preload script.
 * Output: dist/preload/preload.cjs (CommonJS — required for Electron preload)
 * Externalises Electron and Node built-ins.
 */
export default defineConfig({
  build: {
    lib: {
      entry: 'src/preload/preload.ts',
      formats: ['cjs'],
      fileName: () => 'preload.cjs',
    },
    outDir: 'dist/preload',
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
