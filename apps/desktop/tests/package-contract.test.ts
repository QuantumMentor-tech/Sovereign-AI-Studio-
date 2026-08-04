/**
 * Package contract tests — verifies package.json structure.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const pkg = JSON.parse(
  readFileSync(resolve(__dirname, '..', 'package.json'), 'utf8')
) as Record<string, unknown>;

describe('Desktop package.json contract', () => {
  it('has correct package name', () => {
    expect(pkg['name']).toBe('@sovereign/desktop');
  });

  it('is private', () => {
    expect(pkg['private']).toBe(true);
  });

  it('is type module', () => {
    expect(pkg['type']).toBe('module');
  });

  it('has correct main output path', () => {
    expect(pkg['main']).toBe('dist/main/main.js');
  });

  it('has required scripts', () => {
    const scripts = pkg['scripts'] as Record<string, string>;
    const required = ['clean', 'dev', 'build', 'start', 'typecheck', 'test', 'verify:build'];
    for (const s of required) {
      expect(scripts, `Missing script: ${s}`).toHaveProperty(s);
    }
  });

  it('has no postinstall script', () => {
    const scripts = pkg['scripts'] as Record<string, unknown> | undefined;
    expect(scripts?.['postinstall']).toBeUndefined();
  });

  it('has no preinstall script', () => {
    const scripts = pkg['scripts'] as Record<string, unknown> | undefined;
    expect(scripts?.['preinstall']).toBeUndefined();
  });

  it('electron is a development dependency', () => {
    const devDeps = pkg['devDependencies'] as Record<string, unknown>;
    const prodDeps = pkg['dependencies'] as Record<string, unknown>;
    expect(devDeps).toHaveProperty('electron');
    expect(prodDeps).not.toHaveProperty('electron');
  });

  it('react and react-dom are production dependencies', () => {
    const prodDeps = pkg['dependencies'] as Record<string, unknown>;
    expect(prodDeps).toHaveProperty('react');
    expect(prodDeps).toHaveProperty('react-dom');
  });

  it('has no router dependency', () => {
    const all = {
      ...(pkg['dependencies'] as object),
      ...(pkg['devDependencies'] as object),
    };
    expect(all).not.toHaveProperty('react-router');
    expect(all).not.toHaveProperty('react-router-dom');
  });

  it('has no global state library', () => {
    const all = {
      ...(pkg['dependencies'] as object),
      ...(pkg['devDependencies'] as object),
    };
    expect(all).not.toHaveProperty('zustand');
    expect(all).not.toHaveProperty('redux');
    expect(all).not.toHaveProperty('mobx');
  });

  it('has no backend or provider dependency', () => {
    const all = {
      ...(pkg['dependencies'] as object),
      ...(pkg['devDependencies'] as object),
    };
    expect(all).not.toHaveProperty('fastapi');
    expect(all).not.toHaveProperty('openai');
    expect(all).not.toHaveProperty('anthropic');
  });

  it('has no packaging tools', () => {
    const all = {
      ...(pkg['dependencies'] as object),
      ...(pkg['devDependencies'] as object),
    };
    expect(all).not.toHaveProperty('@electron-forge/core');
    expect(all).not.toHaveProperty('electron-builder');
    expect(all).not.toHaveProperty('electron-packager');
  });

  it('has no dependency using latest tag', () => {
    const allDeps = {
      ...(pkg['dependencies'] as Record<string, string>),
      ...(pkg['devDependencies'] as Record<string, string>),
    };
    for (const [name, version] of Object.entries(allDeps)) {
      expect(version, `${name} must not use "latest"`).not.toBe('latest');
    }
  });
});
