// PT-M19 (ADR PT-0021): amounts in an office's own currency. Money arrives as integer minor
// units of its currency (two decimals; the yen none); US dollars use the shell's formatMoney.

const MINOR_UNITS: Record<string, number> = { JPY: 0 };

export function minorUnits(currency: string): number {
  return MINOR_UNITS[currency] ?? 2;
}

/** A whole amount in its currency, e.g. 123456789 GBP minor units -> "£1,234,568". */
export function formatLocalWhole(minor: number, currency: string): string {
  const value = minor / 10 ** minorUnits(currency);
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
    minimumFractionDigits: 0,
  }).format(value);
}

/** A rate as US dollars for one unit, e.g. 1.2330 -> "$1.2330 per GBP". */
export function formatRate(rate: number, currency: string): string {
  return `$${rate.toFixed(4)} per ${currency}`;
}
