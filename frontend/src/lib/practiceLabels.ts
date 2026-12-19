// PT-M30c (playtest A-15): screens that show practice labels wait for them, so a table never
// shows a practice's key ("corporate_ma") while the practices request is still in flight.
import { usePracticeLabels, usePracticeMarket } from './api';

/** The practice key -> label lookup, and whether the labels have arrived (or failed). */
export function usePracticeLabelsReady(slug: string): {
  practice: (key: string) => string;
  ready: boolean;
} {
  const market = usePracticeMarket(slug);
  const practice = usePracticeLabels(slug);
  return { practice, ready: market.data !== undefined || market.isError };
}
