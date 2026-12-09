import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'node',
    setupFiles: ['./tests/setup.ts'],
    include: ['tests/**/*.test.ts', 'tests/**/*.test.tsx'],
    exclude: ['node_modules', 'dist'],
    reporters: ['verbose'],
    maxWorkers: 4,
    testTimeout: 10_000,
    environmentMatchGlobs: [
      ['tests/**/*.test.tsx', 'jsdom'],
      ['tests/renderer-*.test.ts', 'jsdom'],
    ],
    server: {
      deps: {
        // Don't try to pre-bundle electron in vitest
        external: ['electron'],
      },
    },
  },
});
