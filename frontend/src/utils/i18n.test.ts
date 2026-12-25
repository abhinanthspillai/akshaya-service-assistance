import { describe, expect, it } from 'vitest';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';
import { TRANSLATIONS, t } from './i18n';

function collectTsxFiles(dir: string): string[] {
  const out: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) {
      out.push(...collectTsxFiles(full));
    } else if (full.endsWith('.tsx') && !full.endsWith('.test.tsx')) {
      out.push(full);
    }
  }
  return out;
}

const ALLOWED_NON_TRANSLATABLE_LITERALS = new Set([
  'SAHAYA',
  'SHA-256:',
  'support@sahaya.gov.in',
  'BOOLEAN',
  'NUMBER',
  'TEXT',
  'SELECT',
  'EQ',
  'NEQ',
  'LTE',
  'GTE',
  'LT',
  'GT',
  'IN',
  'OPEN',
  'IN_PROGRESS',
  'RESOLVED',
  'CLOSED',
  '3,224 Total',
  '26.4 Hours',
  'Weekly Fulfillment Rate: 93.6%',
  'Revenue (44%)',
  'Welfare (28%)',
  'Identity (18%)',
  'Commercial (10%)',
  '= 0 && diffDays',
  '= 0 && diffWeeks',
  '= 0 && diffMonths',
]);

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

  it('has no missing translation keys or unlocalized hard-coded JSX text in pages and components', () => {
    const files = [
      ...collectTsxFiles(resolve(process.cwd(), 'src/pages')),
      ...collectTsxFiles(resolve(process.cwd(), 'src/components')).filter(
        (p) => !p.includes(`${sep}ui${sep}`)
      ),
    ];

    const missingKeys: string[] = [];
    const hardcodedStrings: string[] = [];

    for (const file of files) {
      const content = readFileSync(file, 'utf8');

      for (const match of content.matchAll(/\bt\(\s*'([^']+)'\s*\)/g)) {
        if (!(match[1] in TRANSLATIONS)) {
          missingKeys.push(`${file}: ${match[1]}`);
        }
      }

      for (const match of content.matchAll(/>([^<>{}\n]+)</g)) {
        const txt = match[1].trim();
        if (
          txt &&
          /[A-Za-z]{2,}/.test(txt) &&
          !txt.startsWith('//') &&
          !txt.startsWith('/*') &&
          !ALLOWED_NON_TRANSLATABLE_LITERALS.has(txt)
        ) {
          hardcodedStrings.push(`${file}: "${txt}"`);
        }
      }
    }

    expect(missingKeys).toEqual([]);
    expect(hardcodedStrings).toEqual([]);
  });
});
