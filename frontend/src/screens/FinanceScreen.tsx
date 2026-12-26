import { FundingPanel } from '../components/FundingPanel';
import { ProfitSplit } from '../components/ProfitSplit';
import { RunBy } from '../components/RunBy';
import {
  Button,
  Card,
  Group,
  SegmentedControl,
  SimpleGrid,
  Stack,
  Table,
  Text,
  Title,
} from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { Loading, LoadError } from '../core/components/ScreenState';
import { useTableViews } from '../hooks/useTableViews';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import { formatPct } from '../lib/units';
import { useLabelledRows } from '../hooks/useLabelledRows';
import {
  useBills,
  useFinance,
  usePartnership,
  usePracticeLabels,
  useRespondDispute,
  type Bill,
  type Finance,
  type Partnership,
} from '../lib/api';
import { RevolverCard } from './PartnershipScreen';
import { formatRate } from '../lib/currency';
import { formatBpPercent, formatMoneyWhole, humanize } from '../core/lib/format';
import { Glossed } from '../components/Term';

// The Finance screen (spec 16; PT-M3b): the revenue chain's KPIs, the P&L in its accrual and
// cash views, the balance sheet, WIP and receivables ageing, and open bills with their
// disputes. Every number arrives from the API; this screen only formats it.

function Tile(props: { label: string; value: string; testId?: string; note?: string }) {
  return (
    <Card withBorder>
      <Text c="dimmed" size="sm">
        <Glossed text={props.label} />
      </Text>
      <Text size="xl" fw={600} data-testid={props.testId}>
        {props.value}
      </Text>
      {props.note && (
        <Text size="xs" c="dimmed">
          <Glossed text={props.note} prose />
        </Text>
      )}
    </Card>
  );
}

const pct = (bp: number | null) => (bp === null ? '—' : formatBpPercent(bp));

function Kpis({ f }: { f: Finance }) {
  const k = f.kpis;
  return (
    <SimpleGrid cols={{ base: 2, md: 5 }}>
      <Tile
        label="Fees last month"
        value={formatMoneyWhole(k.revenue_cents)}
        testId="kpi-revenue"
      />
      <Tile label="Collected last month" value={formatMoneyWhole(k.collections_cents)} />
      <Tile
        label="Utilisation"
        value={pct(k.utilisation_bp)}
        note="billable ÷ capacity, last month"
      />
      <Tile
        label="Realisation"
        value={pct(k.realisation_bp)}
        testId="kpi-realisation"
        note="billed ÷ standard, 12 months"
      />
      <Tile
        label="Collection"
        value={pct(k.collection_bp)}
        testId="kpi-collection"
        note="collected ÷ billed, 12 months"
      />
      <Tile label="Unbilled WIP" value={formatMoneyWhole(k.wip_cents)} />
      <Tile label="Receivables" value={formatMoneyWhole(k.receivables_cents)} />
      <Tile
        label="Lockup"
        value={k.lockup_days === null ? '—' : `${k.lockup_days} days`}
        testId="kpi-lockup"
        note="(WIP + receivables) ÷ daily fees"
      />
      <Tile
        label="Client money held"
        value={formatMoneyWhole(k.client_money_cents)}
        note="the client account: never firm cash"
      />
      <Tile label="Open disputes" value={String(k.open_disputes)} />
    </SimpleGrid>
  );
}

function Statements({ f }: { f: Finance }) {
  const [basis, setBasis] = useState<'accrual' | 'cash'>('accrual');
  const shown = f.statements.filter((s) => s.basis === basis);
  return (
    <Card withBorder data-testid="statements">
      <Group justify="space-between" mb="xs">
        <Title order={4}>Profit and loss</Title>
        <SegmentedControl
          size="xs"
          value={basis}
          onChange={(v) => setBasis(v as 'accrual' | 'cash')}
          data={[
            { label: <Glossed text="Accrual" prose />, value: 'accrual' },
            { label: 'Cash', value: 'cash' },
          ]}
        />
      </Group>
      <SimpleGrid cols={{ base: 1, md: 2 }}>
        {shown.map((s) => (
          <Table key={s.label} data-testid={`pnl-${s.basis}`}>
            <Table.Thead>
              <Table.Tr>
                <Table.Th>
                  <Glossed text={s.label} />
                </Table.Th>
                <Table.Th ta="right">Amount</Table.Th>
              </Table.Tr>
            </Table.Thead>
            <Table.Tbody>
              {s.lines.map((line) => (
                <Table.Tr key={line.account}>
                  <Table.Td>
                    <Glossed text={line.label} prose />
                  </Table.Td>
                  <Table.Td className="tst-num" ta="right">
                    {formatMoneyWhole(line.amount_cents)}
                  </Table.Td>
                </Table.Tr>
              ))}
              <Table.Tr>
                <Table.Td fw={600}>Revenue</Table.Td>
                <Table.Td className="tst-num" ta="right" fw={600}>
                  {formatMoneyWhole(s.revenue_cents)}
                </Table.Td>
              </Table.Tr>
              <Table.Tr>
                <Table.Td fw={600}>Costs</Table.Td>
                <Table.Td className="tst-num" ta="right" fw={600}>
                  {formatMoneyWhole(s.costs_cents)}
                </Table.Td>
              </Table.Tr>
              <Table.Tr>
                <Table.Td fw={600}>Profit</Table.Td>
                <Table.Td className="tst-num" ta="right" fw={600}>
                  {formatMoneyWhole(s.profit_cents)}
                </Table.Td>
              </Table.Tr>
            </Table.Tbody>
          </Table>
        ))}
      </SimpleGrid>
    </Card>
  );
}

// PT-M19 (ADR PT-0021 7): the FX line. Offices abroad keep their books in their own currency
// and the firm consolidates to US dollars each month; a move in a rate shows here and in PEP.
function FxLine({ f }: { f: Finance }) {
  const fx = f.fx;
  if (!fx) return null;
  return (
    <Card withBorder data-testid="fx-line">
      <Title order={4} mb="xs">
        Currencies
      </Title>
      <Table>
        <Table.Tbody>
          {fx.rates.map((r) => (
            <Table.Tr key={r.currency} data-testid={`fx-rate-${r.currency}`}>
              <Table.Td>{r.currency}</Table.Td>
              <Table.Td className="tst-num" ta="right">
                {formatRate(r.rate, r.currency)}
              </Table.Td>
              <Table.Td className="tst-num" ta="right" c={r.change_pct < 0 ? 'red' : 'teal'}>
                {r.change_pct > 0 ? '+' : ''}
                {formatPct(r.change_pct)} on a year
              </Table.Td>
            </Table.Tr>
          ))}
          <Table.Tr>
            <Table.Td>Offices abroad: profit, last 12 months</Table.Td>
            <Table.Td className="tst-num" ta="right" data-testid="fx-abroad-profit">
              {formatMoneyWhole(fx.abroad_profit_12m_cents)}
            </Table.Td>
            <Table.Td className="tst-num" ta="right">
              {formatBpPercent(fx.abroad_share_bp)} of the firm&apos;s
            </Table.Td>
          </Table.Tr>
          <Table.Tr>
            <Table.Td>Net assets abroad (closing rate)</Table.Td>
            <Table.Td className="tst-num" ta="right">
              {formatMoneyWhole(fx.net_assets_cents)}
            </Table.Td>
            <Table.Td />
          </Table.Tr>
          <Table.Tr>
            <Table.Td>Translation reserve</Table.Td>
            <Table.Td className="tst-num" ta="right" data-testid="fx-reserve">
              {formatMoneyWhole(fx.reserve_cents)}
            </Table.Td>
            <Table.Td c="dimmed">in partners&apos; equity</Table.Td>
          </Table.Tr>
        </Table.Tbody>
      </Table>
    </Card>
  );
}

function BalanceSheet({ f }: { f: Finance }) {
  return (
    <Card withBorder>
      <Title order={4} mb="xs">
        Balance sheet
      </Title>
      <Table>
        <Table.Tbody>
          {f.balance_sheet.map((line) => (
            <Table.Tr key={line.account}>
              <Table.Td>
                <Glossed text={line.label} prose />
              </Table.Td>
              <Table.Td c="dimmed">{line.kind}</Table.Td>
              <Table.Td className="tst-num" ta="right">
                {formatMoneyWhole(line.amount_cents)}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
    </Card>
  );
}

function Ageing({
  title,
  rows,
  testId,
}: {
  title: string;
  rows: Finance['wip_ageing'];
  testId: string;
}) {
  return (
    <Card withBorder data-testid={testId}>
      <Title order={4} mb="xs">
        <Glossed text={title} />
      </Title>
      <Table>
        <Table.Tbody>
          {rows.map((b) => (
            <Table.Tr key={b.label}>
              <Table.Td>{b.label}</Table.Td>
              <Table.Td c="dimmed">{b.count}</Table.Td>
              <Table.Td className="tst-num" ta="right">
                {formatMoneyWhole(b.amount_cents)}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
    </Card>
  );
}

const billHelper = createColumnHelper<GameTableFeatures, Bill>();

function billColumns(slug: string, practice: (key: string) => string) {
  return billHelper.columns([
    billHelper.accessor('client', {
      header: 'Client',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <Link to={`/game/${slug}/clients/${row.original.client_id}`}>{row.original.client}</Link>
      ),
    }),
    billHelper.accessor((b) => b.matter ?? 'Flow work', {
      id: 'matter',
      header: 'Matter',
      sortFn: 'alphanumeric',
      cell: ({ row, getValue }) =>
        row.original.matter_id === null ? (
          <Glossed text={getValue()} prose />
        ) : (
          <Link to={`/game/${slug}/matters/${row.original.matter_id}`}>{getValue()}</Link>
        ),
    }),
    billHelper.accessor((b) => practice(b.practice), {
      id: 'practice',
      header: 'Practice',
      sortFn: 'alphanumeric',
    }),
    billHelper.accessor('issued_label', { header: 'Issued', enableSorting: false }),
    billHelper.accessor('age_days', {
      header: 'Age',
      sortFn: 'basic',
      cell: ({ getValue }) => <span className="tst-num">{getValue()} days</span>,
    }),
    billHelper.accessor('billed_cents', {
      header: 'Billed',
      sortFn: 'basic',
      cell: ({ getValue }) => <span className="tst-num">{formatMoneyWhole(getValue())}</span>,
    }),
    billHelper.accessor('outstanding_cents', {
      header: 'Outstanding',
      sortFn: 'basic',
      cell: ({ getValue }) => <span className="tst-num">{formatMoneyWhole(getValue())}</span>,
    }),
    billHelper.accessor((b) => humanize(b.status), {
      id: 'status',
      header: 'Status',
      sortFn: 'alphanumeric',
    }),
  ]);
}

function Bills({ slug, bills }: { slug: string; bills: Bill[] }) {
  const respond = useRespondDispute(slug);
  const practice = usePracticeLabels(slug);
  const columns = useMemo(() => billColumns(slug, practice), [slug, practice]);
  const views = useTableViews('bills', {
    sorting: [{ id: 'age_days', desc: true }],
    columnVisibility: {},
    columnOrder: [],
  });
  const labelled = useLabelledRows(bills, columns);
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: labelled,
    getRowId: (b) => String(b.id),
    ...views.tableProps,
  });
  const disputed = bills.filter((b) => b.dispute !== null);
  return (
    <Card withBorder data-testid="bills">
      <Title order={4} mb="xs">
        Open bills ({bills.length})
      </Title>
      {respond.error && (
        <Text c="red" size="sm">
          {respond.error.message}
        </Text>
      )}
      {disputed.length > 0 && (
        <Stack gap="xs" mb="sm" data-testid="disputes">
          {disputed.map((b) => (
            <Group key={b.id} justify="space-between">
              <Text size="sm">
                {b.client} disputes {formatMoneyWhole(b.dispute?.amount_cents ?? 0)} of{' '}
                {formatMoneyWhole(b.billed_cents)} (<Glossed text={b.matter ?? 'flow work'} prose />
                ); answer by {b.dispute?.expires_label}
              </Text>
              <Group gap={4}>
                {(['concede', 'negotiate', 'hold'] as const).map((choice) => (
                  <Button
                    key={choice}
                    size="xs"
                    variant="light"
                    loading={respond.isPending}
                    onClick={() => respond.mutate({ billId: b.id, choice })}
                  >
                    {choice === 'hold'
                      ? 'Hold firm'
                      : choice === 'concede'
                        ? 'Concede'
                        : 'Negotiate'}
                  </Button>
                ))}
              </Group>
            </Group>
          ))}
        </Stack>
      )}
      <DataTable
        views={views}
        table={table}
        label="Open bills"
        rowTestId="bill-row"
        empty="No bill is outstanding: every bill issued has been paid."
      />
    </Card>
  );
}

// PT-M4: partners' capital and current accounts, draws and the true-up (ADR PT-0003 5-6).
function CapitalAccounts({ p }: { p: Partnership }) {
  return (
    <Card withBorder data-testid="capital-accounts">
      <Title order={4} mb="xs">
        <Glossed
          text={`Capital accounts and draws ${p.draws_suspended ? '(draws suspended)' : ''}`}
        />
      </Title>
      <Table>
        <Table.Thead>
          <Table.Tr>
            <Table.Th>Partner</Table.Th>
            <Table.Th ta="right">Capital</Table.Th>
            <Table.Th ta="right">Required</Table.Th>
            <Table.Th ta="right">
              <Glossed text="Drawn this year" />
            </Table.Th>
            <Table.Th ta="right">Current account</Table.Th>
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {p.partners
            .filter((x) => x.klass === 'equity')
            .map((x) => (
              <Table.Tr key={x.person_id}>
                <Table.Td>{x.name}</Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(x.capital_cents)}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(x.capital_required_cents)}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(x.drawn_ytd_cents)}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(x.current_cents)}
                </Table.Td>
              </Table.Tr>
            ))}
        </Table.Tbody>
      </Table>
      <Text size="xs" c="dimmed">
        <Glossed
          prose
          text={`Capital owed to partners who left: ${formatMoneyWhole(p.capital_returns_cents)}, repaid over three years. True-up owed: ${formatMoneyWhole(p.true_up_owed_cents)}, paid January to April as cash allows.`}
        />
      </Text>
    </Card>
  );
}

export function FinanceScreen() {
  const { slug = '' } = useParams();
  const finance = useFinance(slug);
  const bills = useBills(slug);
  const partnership = usePartnership(slug);
  if (finance.isError)
    return <LoadError title="The accounts could not be read" error={finance.error} />;
  if (!finance.data) return <Loading />;
  const f = finance.data;
  return (
    <Stack>
      <Title order={2}>Finance</Title>
      <RunBy slug={slug} areas={['billing', 'pricing', 'pro_bono']} />
      <Kpis f={f} />
      <FxLine f={f} />
      <Statements f={f} />
      {/* PT-M30e: the same split as Partnership's; the bridge for saves from before it */}
      <ProfitSplit split={f.last_split} />
      {!f.last_split && f.profit_bridge && (
        <Card withBorder data-testid="profit-bridge">
          <Title order={4} mb="xs">
            Two profits, reconciled
          </Title>
          <Text size="sm" mb="xs">
            <Glossed text={f.profit_bridge.text} prose />
          </Text>
          <Table>
            <Table.Tbody>
              {[
                [`Profit in the ${f.profit_bridge.year} accounts`, f.profit_bridge.accounts_cents],
                [
                  f.profit_bridge.working_capital_cents < 0
                    ? 'Plus the fall in unpaid work and bills'
                    : 'Less growth in unpaid work and bills',
                  -f.profit_bridge.working_capital_cents,
                ],
                ['Profit allocated in December', f.profit_bridge.allocated_cents],
              ].map(([label, cents]) => (
                <Table.Tr key={label}>
                  <Table.Td>
                    <Glossed text={String(label)} prose />
                  </Table.Td>
                  <Table.Td className="tst-num" ta="right">
                    {formatMoneyWhole(Number(cents))}
                  </Table.Td>
                </Table.Tr>
              ))}
            </Table.Tbody>
          </Table>
          <Text size="xs" c="dimmed" mt="xs">
            <Glossed
              prose
              text="Partnership's PEP and profit are the allocated ones. Overview and History use the accounts' profit over twelve months. Undistributed profit on the balance sheet is what earlier years earned in the accounts and has not been allocated."
            />
          </Text>
        </Card>
      )}
      <SimpleGrid cols={{ base: 1, md: 3 }}>
        <BalanceSheet f={f} />
        <Ageing title="Unbilled WIP by age" rows={f.wip_ageing} testId="wip-ageing" />
        <Ageing title="Receivables by age" rows={f.receivables_ageing} testId="ar-ageing" />
      </SimpleGrid>
      {bills.isError ? (
        <LoadError title="The open bills could not be read" error={bills.error} />
      ) : bills.data ? (
        <Bills slug={slug} bills={bills.data} />
      ) : (
        <Loading label="Loading the open bills" />
      )}
      {partnership.data && (
        <SimpleGrid cols={{ base: 1, md: 2 }}>
          <CapitalAccounts p={partnership.data} />
          <RevolverCard p={partnership.data} />
        </SimpleGrid>
      )}
      <FundingPanel slug={slug} />
    </Stack>
  );
}
