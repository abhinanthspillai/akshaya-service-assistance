import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { TRANSLATIONS, t } from './i18n';

describe('i18n & Malayalam translations', () => {
  it('provides non-empty English and Malayalam strings for every key', () => {
    const keys = Object.keys(TRANSLATIONS);
    expect(keys.length).toBeGreaterThan(20);
    for (const key of keys) {
      expect(TRANSLATIONS[key].en.trim().length).toBeGreaterThan(0);
      expect(TRANSLATIONS[key].ml.trim().length).toBeGreaterThan(0);
      expect(t(key, 'en')).toBe(TRANSLATIONS[key].en);
      expect(t(key, 'ml')).toBe(TRANSLATIONS[key].ml);
    }
  });

  it('PWA service worker never caches API responses, documents, or certificates', () => {
    const sw = readFileSync(resolve(process.cwd(), 'public/sw.js'), 'utf8');
    expect(sw).toContain("path.startsWith('/api/')");
    expect(sw).toContain("path.includes('/documents')");
    expect(sw).toContain("path.includes('/certificate')");
    expect(sw).toContain('/offline.html');
  });
});
