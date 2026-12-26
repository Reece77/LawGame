import { Text } from '@mantine/core';
import type { VoteForecast } from '../lib/previewsApi';
import { formatDecimal, formatRange } from '../lib/units';

// PT-M30f (D-2): a vote's forecast in one sentence, the same wherever a vote is previewed.
export function ForecastLine({ vote, testId }: { vote: VoteForecast; testId?: string }) {
  const color =
    vote.verdict === 'likely to pass'
      ? 'teal'
      : vote.verdict === 'likely to fail'
        ? 'red'
        : 'yellow';
  const votes = (v: number) => (Number.isInteger(v) ? String(v) : formatDecimal(v));
  return (
    <Text size="sm" data-testid={testId ?? 'vote-forecast'}>
      Your partners:{' '}
      <Text span c={color} fw={600}>
        {vote.verdict}
      </Text>
      . {formatRange(votes(vote.yes_lo), votes(vote.yes_hi))} of {votes(vote.total)} votes expected
      in favour (four times in five); {votes(vote.needed)} needed.
    </Text>
  );
}
