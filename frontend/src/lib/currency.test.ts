import { describe, expect, it } from 'vitest';
import { formatLocalWhole, formatRate, minorUnits } from './currency';

describe('currency', () => {
  it('formats minor units in their own currency', () => {
    expect(formatLocalWhole(123456789, 'GBP')).toBe('£1,234,568');
    expect(formatLocalWhole(150000, 'JPY')).toBe('¥150,000');
    expect(formatLocalWhole(-5000, 'EUR')).toBe('-€50');
    expect(minorUnits('JPY')).toBe(0);
    expect(minorUnits('GBP')).toBe(2);
  });
  it('shows a rate in dollars per unit', () => {
    expect(formatRate(1.233, 'GBP')).toBe('$1.2330 per GBP');
  });
});
