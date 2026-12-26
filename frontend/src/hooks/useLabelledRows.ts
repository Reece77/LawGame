import { useMemo } from 'react';

/** PT-M30f (A-15): a table caches each row's column values, so names that arrive after the rows
 * (the practices' labels) would never show. New columns give new rows, read again. */
export function useLabelledRows<T>(rows: T[], columns: unknown): T[] {
  return useMemo(() => (columns ? [...rows] : rows), [rows, columns]);
}
