// PT-M30c: one pattern for the units the shell's format.ts does not cover. Every screen
// shows hours, percentages, ranges and multiples through these (or the shell's
// formatMoney, formatMoneyWhole, formatHours, formatBpPercent and formatRatio), so the
// same number reads the same way everywhere. src/lib/units.test.ts scans the screens
// for the hand-made forms these replace.
import { formatHours } from '../core/lib/format';

/** Integer tenths of an hour from the API: 1234 -> "123.4 h". */
export function formatTenths(tenths: number): string {
  return formatHours(tenths / 10);
}

/** A whole or decimal percentage the API already computed: 12 -> "12%", 2.5 -> "2.5%". */
export function formatPct(pct: number): string {
  const rounded = Math.round(pct * 10) / 10;
  return `${rounded}%`;
}

/** A revealed range: (3, 7) -> "3–7", (5, 5) -> "5"; an en dash, never a hyphen. */
export function formatRange(lo: number | string, hi: number | string, unit = ''): string {
  return lo === hi ? `${lo}${unit}` : `${lo}–${hi}${unit}`;
}

/** A percentage range: (40, 60) -> "40–60%". */
export function formatPctRange(lo: number, hi: number): string {
  return formatRange(Math.round(lo), Math.round(hi), '%');
}

/** Basis points as a multiple: 15000 -> "1.50×". */
export function formatBpMultiple(bp: number): string {
  return `${(bp / 10000).toFixed(2)}×`;
}

/** A count or weight the API sent with decimals: (12.345) -> "12.3", (1234.5, 1) -> "1,234.5". */
export function formatDecimal(value: number, digits = 1): string {
  return new Intl.NumberFormat('en-US', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value);
}

/** A yes-or-no setting: true -> "Yes". */
export function formatYesNo(value: boolean): string {
  return value ? 'Yes' : 'No';
}
