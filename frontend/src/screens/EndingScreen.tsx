import { Alert, Button, Card, Group, SimpleGrid, Stack, Table, Text, Title } from '@mantine/core';
import { Link, useParams } from 'react-router';
import { Glossed } from '../components/Term';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatMoneyWhole, formatWhole } from '../core/lib/format';
import { useEnding, type Ending } from '../lib/previewsApi';

// PT-M30f (issue 70, D-1): the end of the campaign. The firm's story in plain sentences, its
// score with the parts that make it, its place among the rivals and its milestones. Every
// figure is the API's; the save stays open to look around.
type Year = NonNullable<Ending['first_year']>;

function YearRow({ label, y }: { label: string; y: Year }) {
  return (
    <Table.Tr>
      <Table.Td>
        {label} ({y.year})
      </Table.Td>
      <Table.Td className="tst-num">{formatMoneyWhole(y.revenue_cents)}</Table.Td>
      <Table.Td className="tst-num">
        {y.pep_cents === null ? '—' : formatMoneyWhole(y.pep_cents)}
      </Table.Td>
      <Table.Td className="tst-num">{y.equity_partners}</Table.Td>
      <Table.Td className="tst-num">
        {y.rank === null ? '—' : `${y.rank} of ${y.firms_ranked}`}
      </Table.Td>
    </Table.Tr>
  );
}

function Story({ e }: { e: Ending }) {
  return (
    <Card withBorder data-testid="ending-story">
      <Title order={4} mb="xs">
        {e.firm_name}
      </Title>
      <Stack gap={6}>
        {e.story.map((line) => (
          <Text key={line}>
            <Glossed text={line} prose />
          </Text>
        ))}
        {e.leaders.length > 0 && (
          <Text size="sm" c="dimmed">
            You played{' '}
            {e.leaders
              .map((l) => `${l.name} (${l.from_label} to ${l.to_label ?? 'the end'})`)
              .join(', then ')}
            .
          </Text>
        )}
      </Stack>
    </Card>
  );
}

function Score({ e }: { e: Ending }) {
  return (
    <Card withBorder data-testid="ending-score">
      <Text c="dimmed" size="sm">
        <Glossed text="Your legacy score" prose />
      </Text>
      <Text size="xl" fw={700} data-testid="ending-total">
        {formatWhole(e.score)}
      </Text>
      <Table mt="xs">
        <Table.Tbody>
          {e.score_parts.map((p) => (
            <Table.Tr key={p.label}>
              <Table.Td>
                <Glossed text={p.label} prose />
              </Table.Td>
              <Table.Td className="tst-num" ta="right">
                {formatWhole(p.points)}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
    </Card>
  );
}

export function EndingScreen() {
  const { slug = '' } = useParams();
  const q = useEnding(slug);
  if (q.isError) return <LoadError title="The ending could not be read" error={q.error} />;
  if (!q.data) return <Loading />;
  const e = q.data;
  return (
    <Stack data-testid="ending-screen">
      <Title order={2}>{e.title}</Title>
      {!e.ended && (
        <Alert color="gray">
          The campaign still runs: this is the story so far. It is told in full when it ends.
        </Alert>
      )}
      <SimpleGrid cols={{ base: 1, lg: 2 }}>
        <Story e={e} />
        <Score e={e} />
      </SimpleGrid>
      {e.first_year && e.best_year && e.last_year && (
        <Card withBorder data-testid="ending-years">
          <Title order={4} mb="xs">
            Then and now
          </Title>
          <Table>
            <Table.Thead>
              <Table.Tr>
                <Table.Th>Year</Table.Th>
                <Table.Th>Revenue</Table.Th>
                <Table.Th>
                  <Glossed text="PEP" />
                </Table.Th>
                <Table.Th>
                  <Glossed text="Equity partners" />
                </Table.Th>
                <Table.Th>Rank by revenue</Table.Th>
              </Table.Tr>
            </Table.Thead>
            <Table.Tbody>
              <YearRow label="First full year" y={e.first_year} />
              <YearRow label="Best year" y={e.best_year} />
              <YearRow label="Last full year" y={e.last_year} />
            </Table.Tbody>
          </Table>
        </Card>
      )}
      <SimpleGrid cols={{ base: 1, lg: 2 }}>
        {e.ranking.length > 0 && (
          <Card withBorder data-testid="ending-ranking">
            <Title order={4} mb="xs">
              Your firm among the rest, {e.ranking_year}
            </Title>
            <Table>
              <Table.Tbody>
                {e.ranking.map((r) => (
                  <Table.Tr key={r.rank} fw={r.is_you ? 700 : undefined}>
                    <Table.Td className="tst-num">{r.rank}</Table.Td>
                    <Table.Td>
                      {r.name}
                      {r.is_you && ' (you)'}
                    </Table.Td>
                    <Table.Td className="tst-num" ta="right">
                      {formatMoneyWhole(r.revenue_cents)}
                    </Table.Td>
                  </Table.Tr>
                ))}
              </Table.Tbody>
            </Table>
          </Card>
        )}
        <Card withBorder data-testid="ending-milestones">
          <Title order={4} mb="xs">
            The last milestones
          </Title>
          {e.milestones.length === 0 ? (
            <Text size="sm" c="dimmed">
              No milestones on the record.
            </Text>
          ) : (
            <Stack gap={4}>
              {e.milestones.map((t) => (
                <Text size="sm" key={`${t.turn}-${t.kind}-${t.title}`}>
                  <Text span c="dimmed">
                    {t.date_label}
                  </Text>{' '}
                  <Glossed text={t.title} prose />
                </Text>
              ))}
            </Stack>
          )}
        </Card>
      </SimpleGrid>
      <Group>
        <Button component={Link} to={`/game/${slug}/history`} variant="light">
          The full history
        </Button>
        <Button component={Link} to={`/game/${slug}/founder`} variant="light">
          Your own life
        </Button>
        <Button component={Link} to="/new">
          Found another firm
        </Button>
      </Group>
    </Stack>
  );
}
