import { Card, Group, Table, Text, Title } from '@mantine/core';
import { useParams } from 'react-router';
import { Guidance } from '../components/Guidance';
import { useGame, usePayroll, useTexts } from '../lib/api';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatMoney, formatMoneyWhole, formatMonths, formatWhole } from '../core/lib/format';
import { Glossed } from '../components/Term';
import { useFirmSummary, type FirmSummary } from '../lib/previewsApi';
import { useMergers } from '../lib/mergersApi';
import { ExitCard, VereinCard } from './MergersScreen';

// PT-M30f (A-3): the firm at a glance: its lawyers, revenue, PEP, revolver and lockup.
function Tile({ label, value, note }: { label: string; value: string; note?: string }) {
  return (
    <Card withBorder miw={150}>
      <Text c="dimmed" size="sm">
        <Glossed text={label} prose />
      </Text>
      <Text size="xl" fw={600}>
        {value}
      </Text>
      {note && (
        <Text size="xs" c="dimmed">
          {note}
        </Text>
      )}
    </Card>
  );
}

function Summary({ s }: { s: FirmSummary }) {
  const months = s.revenue_months;
  return (
    <Group align="stretch" data-testid="firm-summary">
      <Tile
        label="Lawyers"
        value={formatWhole(s.lawyers)}
        note={
          s.lawyers_year_ago === null ? undefined : `${formatWhole(s.lawyers_year_ago)} a year ago`
        }
      />
      <Tile
        label="Revenue"
        value={formatMoneyWhole(s.revenue_12m_cents)}
        note={months === 12 ? 'last 12 months' : `${formatMonths(months)} played`}
      />
      <Tile
        label="PEP"
        value={s.pep_cents === null ? '—' : formatMoneyWhole(s.pep_cents)}
        note="last 12 months"
      />
      <Tile label="Revolver drawn" value={formatMoneyWhole(s.revolver_drawn_cents)} />
      <Tile label="Lockup" value={s.lockup_days === null ? '—' : `${s.lockup_days} days`} />
    </Group>
  );
}

export function OverviewScreen() {
  const { slug = '' } = useParams();
  const game = useGame(slug);
  const payroll = usePayroll(slug);
  const news = useTexts(slug, 'headlines');
  const latest = news.data?.[0];
  const summary = useFirmSummary(slug);
  const mergers = useMergers(slug); // PT-M13: the firm's verein, or the exit
  if (game.isPending) return <Loading />;
  if (game.isError) return <LoadError title="The save could not be read" error={game.error} />;
  const g = game.data;
  const s = summary.data;
  return (
    <>
      <Title order={2} mb="md">
        Overview
      </Title>
      <Group align="stretch">
        <Card withBorder miw={200}>
          <Text c="dimmed" size="sm">
            Cash
          </Text>
          <Text size="xl" fw={600} data-testid="cash">
            {formatMoney(g.cash_cents)}
          </Text>
        </Card>
        <Card withBorder miw={200}>
          <Text c="dimmed" size="sm">
            Month
          </Text>
          <Text size="xl" fw={600}>
            {g.turn + 1 > g.turns_in_campaign ? g.turns_in_campaign : g.turn + 1} of{' '}
            {g.turns_in_campaign}
          </Text>
        </Card>
        {s && <Summary s={s} />}
      </Group>
      {summary.isError && (
        <LoadError title="The firm's summary could not be read" error={summary.error} />
      )}
      {mergers.data && (mergers.data.verein || mergers.data.exit) && (
        <Group mt="md" align="stretch" maw={760}>
          <ExitCard m={mergers.data} />
          <VereinCard m={mergers.data} />
        </Group>
      )}
      <Guidance slug={slug} />
      {latest && (
        <Card withBorder mt="md" maw={560} data-testid="legal-news">
          <Title order={4}>Legal news, {latest.date_label}</Title>
          <Text size="sm" style={{ whiteSpace: 'pre-line' }}>
            <Glossed text={latest.text} prose />
          </Text>
        </Card>
      )}
      {payroll.data && (
        <Card withBorder mt="md" maw={560} data-testid="payroll">
          <Title order={4}>Payroll and costs this month</Title>
          <Text size="sm" c="dimmed" mb="xs">
            {payroll.data.headcount} people on the books; salaries{' '}
            {formatMoneyWhole(payroll.data.annual_salaries_cents)} a year. Year-end bonuses are paid
            in {payroll.data.bonus_month_label} (about{' '}
            {formatMoneyWhole(payroll.data.bonus_estimate_cents)} at today&apos;s staff).
          </Text>
          <Table>
            <Table.Tbody>
              {payroll.data.lines
                .filter((line) => line.amount_cents !== 0)
                .map((line) => (
                  <Table.Tr key={line.label}>
                    <Table.Td>{line.label}</Table.Td>
                    <Table.Td className="tst-num" ta="right">
                      {formatMoneyWhole(line.amount_cents)}
                    </Table.Td>
                  </Table.Tr>
                ))}
              <Table.Tr>
                <Table.Td fw={600}>Total</Table.Td>
                <Table.Td className="tst-num" ta="right" fw={600} data-testid="payroll-total">
                  {formatMoneyWhole(payroll.data.total_cents)}
                </Table.Td>
              </Table.Tr>
            </Table.Tbody>
          </Table>
        </Card>
      )}
    </>
  );
}
