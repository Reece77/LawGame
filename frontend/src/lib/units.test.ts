import { describe, expect, it } from 'vitest';
import {
  formatBpMultiple,
  formatDecimal,
  formatPct,
  formatPctRange,
  formatRange,
  formatTenths,
  formatYesNo,
} from './units';

// PT-M30c sub-task 3: one pattern for hours, percentages, ranges and multiples. The helpers are
// tested here, and the screens and components are scanned for the hand-made forms they replace.

describe('unit helpers', () => {
  it('shows integer tenths of an hour as hours', () => {
    expect(formatTenths(1234)).toBe('123.4 h');
    expect(formatTenths(11180)).toBe('1,118 h');
    expect(formatTenths(0)).toBe('0 h');
  });
  it('shows a percentage the API computed, to at most one decimal', () => {
    expect(formatPct(12)).toBe('12%');
    expect(formatPct(2.5)).toBe('2.5%');
    expect(formatPct(33.333)).toBe('33.3%');
    expect(formatPct(-4)).toBe('-4%');
  });
  it('joins a range with an en dash, and a point range as one value', () => {
    expect(formatRange(3, 7)).toBe('3–7');
    expect(formatRange(5, 5)).toBe('5');
    expect(formatRange('$1k', '$2k')).toBe('$1k–$2k');
    expect(formatRange(14, 17, ' votes')).toBe('14–17 votes');
    expect(formatPctRange(40, 60)).toBe('40–60%');
    expect(formatPctRange(39.6, 60.4)).toBe('40–60%');
    expect(formatPctRange(50, 50)).toBe('50%');
  });
  it('shows basis points as a multiple', () => {
    expect(formatBpMultiple(15000)).toBe('1.50×');
    expect(formatBpMultiple(10000)).toBe('1.00×');
    expect(formatBpMultiple(22500)).toBe('2.25×');
  });
  it('shows a decimal count with grouping and fixed places', () => {
    expect(formatDecimal(12.345)).toBe('12.3');
    expect(formatDecimal(1234.5, 1)).toBe('1,234.5');
    expect(formatDecimal(0.876, 2)).toBe('0.88');
    expect(formatDecimal(3, 1)).toBe('3.0');
  });
  it('shows a boolean as Yes or No', () => {
    expect(formatYesNo(true)).toBe('Yes');
    expect(formatYesNo(false)).toBe('No');
  });
});

const SOURCES = import.meta.glob('../{screens,components}/**/*.tsx', {
  query: '?raw',
  import: 'default',
  eager: true,
}) as Record<string, string>;

// React keys, test ids and row ids join two values with a hyphen on purpose: they are not
// ranges a player reads.
const ID_LINE = /key=|key:|data-testid|testId|getRowId/;

interface Rule {
  name: string;
  test: (line: string) => boolean;
}

const RULES: Rule[] = [
  { name: 'a percent sign glued to an expression (use formatPct)', test: (l) => /\}%/.test(l) },
  {
    name: 'a hyphen between two expressions as a range (use formatRange)',
    test: (l) => !ID_LINE.test(l) && /\}-\{|\}-\$\{|\}-\s*$/.test(l),
  },
  {
    name: 'formatHours on tenths (use formatTenths)',
    test: (l) => /formatHours\([^)]*tenths/.test(l),
  },
  { name: '.toFixed( in a screen (use the units helpers)', test: (l) => /\.toFixed\(/.test(l) },
];

function findings(rule: Rule): string[] {
  const out: string[] = [];
  for (const [path, source] of Object.entries(SOURCES)) {
    source.split('\n').forEach((line, i) => {
      if (rule.test(line)) out.push(`${path.replace('../', '')}:${i + 1}: ${line.trim()}`);
    });
  }
  return out;
}

describe('screens and components use the unit helpers', () => {
  it('reads the sources', () => {
    expect(Object.keys(SOURCES).length).toBeGreaterThan(40);
  });
  for (const rule of RULES) {
    it(`has no ${rule.name}`, () => {
      expect(findings(rule)).toEqual([]);
    });
  }
  it('flags each hand-made form it looks for', () => {
    const [pct, range, tenths, fixed] = RULES;
    expect(pct.test('<Text>{x.share_pct}%</Text>')).toBe(true);
    expect(pct.test('label: `${v}% of fees`')).toBe(true);
    expect(range.test('{r.lo}-{r.hi}')).toBe(true);
    expect(range.test('`${r.lo}-${r.hi}`')).toBe(true);
    expect(range.test('{formatMoneyShort(lo)}-')).toBe(true);
    expect(range.test('<Text key={`${a}-${b}`}>')).toBe(false);
    expect(range.test('data-testid={`seat-${k}-${s}`}')).toBe(false);
    expect(tenths.test('{formatHours(c.used_tenths)}')).toBe(true);
    expect(tenths.test('{formatHours(c.hours)}')).toBe(false);
    expect(fixed.test('{(bp / 100).toFixed(1)}')).toBe(true);
  });
});
