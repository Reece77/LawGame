import { Badge, List, Stack, Text } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { humanize } from '../core/lib/format';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import {
  useChallengeRankings,
  useMode,
  type ChallengeRanking,
  type RankingRow,
} from '../lib/modesApi';
import { DataTable } from './DataTable';
import { LoadError } from '../core/components/ScreenState';

// PT-M29 sub-task 4: this save's challenge (goals, rules, deadline, verdict) and the save
// directory's challenge rankings, each challenge's best games (rankings.json, beside the saves).

const helper = createColumnHelper<GameTableFeatures, RankingRow>();
const columns = helper.columns([
  helper.accessor('firm_name', { header: 'Firm', sortFn: 'alphanumeric' }),
  helper.accessor('save', { header: 'Save', sortFn: 'alphanumeric' }),
  helper.accessor('difficulty', {
    header: 'Difficulty',
    sortFn: 'alphanumeric',
    cell: (c) => humanize(c.getValue()),
  }),
  helper.accessor('result', {
    header: 'Result',
    sortFn: 'alphanumeric',
    cell: (c) =>
      c.getValue() === 'success' ? (
        <Badge size="xs" color="green">
          Met
        </Badge>
      ) : (
        <Badge size="xs" color="red" variant="light">
          Failed
        </Badge>
      ),
  }),
  helper.accessor('month_label', { header: 'Judged', sortFn: 'alphanumeric' }),
  helper.accessor('score', {
    header: 'Score',
    sortFn: 'basic',
    cell: (c) => <span className="tst-num">{c.getValue()}</span>,
  }),
]);

function ChallengeTable({ ranking, save }: { ranking: ChallengeRanking; save: string }) {
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: ranking.rows,
    getRowId: (r) => r.save,
  });
  return (
    <div className="tst-panel" data-testid={`challenge-ranking-${ranking.challenge}`}>
      <h3 className="tst-ptitle">{ranking.name}</h3>
      <DataTable
        table={table}
        label={ranking.name}
        selectedRowId={ranking.rows.some((r) => r.save === save) ? save : undefined}
        empty="No finished games yet."
      />
    </div>
  );
}

export function ChallengeRankings({ slug }: { slug: string }) {
  const mode = useMode(slug);
  const q = useChallengeRankings();
  if (q.isError)
    return <LoadError title="The challenge rankings could not be read" error={q.error} />;
  const c = mode.data?.challenge;
  return (
    <Stack gap="md" data-testid="challenge-rankings">
      {c ? (
        <div className="tst-panel" data-testid="this-challenge">
          <h3 className="tst-ptitle">This game: {c.name}</h3>
          <Text size="sm">{c.description}</Text>
          <List size="sm" mt="xs">
            {c.goals.map((g) => (
              <List.Item key={g}>{g}</List.Item>
            ))}
            {c.keep.map((g) => (
              <List.Item key={g}>Throughout: {g}</List.Item>
            ))}
            {c.limits.map((l) => (
              <List.Item key={l}>Rule: {l}</List.Item>
            ))}
          </List>
          <Text size="sm" mt="xs">
            {mode.data?.result === 'success'
              ? `Met in ${mode.data.result_label}: ${mode.data.score} points.`
              : mode.data?.result === 'failure'
                ? `Failed in ${mode.data.result_label}.`
                : `Judged by ${c.deadline_label}.`}
          </Text>
        </div>
      ) : (
        <Text c="dimmed" size="sm">
          This game is a campaign, not a challenge. Start a challenge from New Game.
        </Text>
      )}
      {(q.data ?? []).map((r) => (
        <ChallengeTable key={r.challenge} ranking={r} save={slug} />
      ))}
    </Stack>
  );
}
