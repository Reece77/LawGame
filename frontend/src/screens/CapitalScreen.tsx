import { Badge, Button, Group, NumberInput, Stack, Text, Title } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useState } from 'react';
import { useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { Sparkline } from '../components/Sparkline';
import {
  formatBpPercent,
  formatMoney,
  formatMoneyWhole,
  formatRatio,
  humanize,
} from '../core/lib/format';
import {
  useAnswerOffer,
  useCapital,
  useListShares,
  usePlaceShares,
  useProposeConversion,
  type CapitalEarnOut,
  type CapitalEntity,
  type CapitalHolder,
  type CapitalInvestor,
  type CapitalNews,
  type CapitalOffer,
  type CapitalOption,
  type ListedFirm,
} from '../lib/capitalApi';
import { minorUnits } from '../lib/currency';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import { formatDecimal } from '../lib/units';
import { Loading, LoadError } from '../core/components/ScreenState';
import { Glossed } from '../components/Term';

// Capital (PT-M24; ADR PT-0026): converting to an ABS, a company or an MSO where the dated rules
// allow; each entity's cap table, salaries, dividends and share price; investors and their
// offers; partners' earn-outs; and the real listed law firms as market history. Every number
// is the API's: the screen formats, it never computes a game value.

const ROUTE_LABEL: Record<string, string> = {
  abs: 'ABS (alternative business structure)',
  company: 'Company (the whole firm)',
  mso: 'MSO (management services company)',
};

/** An amount in a currency's own minor units, e.g. 12345 GBP -> "123.45 GBP" (yen: none). */
function minor(amount: number, currency: string): string {
  const digits = minorUnits(currency);
  return `${formatDecimal(amount / 10 ** digits, digits)} ${currency}`;
}

const optionHelper = createColumnHelper<GameTableFeatures, CapitalOption>();
function optionColumns(propose: ReturnType<typeof useProposeConversion>) {
  return optionHelper.columns([
    optionHelper.accessor('bar_label', { header: 'Bar', sortFn: 'alphanumeric' }),
    optionHelper.accessor('route', {
      header: 'Route',
      sortFn: 'alphanumeric',
      cell: ({ getValue }) => <Glossed text={ROUTE_LABEL[getValue()] ?? humanize(getValue())} />,
    }),
    optionHelper.display({
      id: 'allowed',
      header: 'Now',
      cell: ({ row }) =>
        row.original.allowed ? (
          <Button
            size="compact-xs"
            loading={propose.isPending}
            onClick={() =>
              propose.mutate({
                route: row.original.route as 'abs' | 'company' | 'mso',
                bar: row.original.bar,
              })
            }
            data-testid={`convert-${row.original.route}-${row.original.bar}`}
          >
            Propose to the partners
          </Button>
        ) : (
          <span
            className="tst-muted"
            data-testid={`refused-${row.original.route}-${row.original.bar}`}
          >
            {row.original.reason}
          </span>
        ),
    }),
  ]);
}

const holderHelper = createColumnHelper<GameTableFeatures, CapitalHolder>();
const holderColumns = holderHelper.columns([
  holderHelper.accessor('name', { header: 'Holder', sortFn: 'alphanumeric' }),
  holderHelper.accessor('kind', {
    header: 'Kind',
    sortFn: 'alphanumeric',
    cell: ({ getValue }) => humanize(getValue()),
  }),
  holderHelper.accessor('shares', {
    header: 'Shares',
    sortFn: 'basic',
    cell: ({ getValue }) => getValue().toLocaleString('en-US'),
  }),
  holderHelper.accessor('bp', {
    header: 'Share',
    sortFn: 'basic',
    cell: ({ getValue }) => formatBpPercent(getValue()),
  }),
]);

function EntityPanel({ slug, e }: { slug: string; e: CapitalEntity }) {
  const list = useListShares(slug);
  const place = usePlaceShares(slug);
  const [floatBp, setFloatBp] = useState(2500);
  const [placeBp, setPlaceBp] = useState(500);
  const holders = useTable({
    features: gameTableFeatures,
    columns: holderColumns,
    data: e.holders,
    getRowId: (h) => `${h.kind}-${h.holder_id}`,
  });
  const error = list.error ?? place.error;
  return (
    <div className="tst-panel" data-testid={`entity-${e.id}`}>
      <Group justify="space-between">
        <h3 className="tst-ptitle">
          <Glossed text={ROUTE_LABEL[e.route] ?? e.route} /> · {e.bar_label}
        </h3>
        <Badge data-testid={`entity-status-${e.id}`} variant="light">
          {humanize(e.status)}
        </Badge>
      </Group>
      <Text size="sm" c="dimmed">
        Proposed {e.proposed_label} · licensed from {e.effective_label} · outside holders{' '}
        <span data-testid={`entity-outside-${e.id}`}>{formatBpPercent(e.outside_bp)}</span> ·
        outside dividends paid {formatMoneyWhole(e.outside_dividends_cents)}
        {e.lock_until_label && <> · partners locked in until {e.lock_until_label}</>}
      </Text>
      {e.listed && e.price_cents !== null && e.price_cents !== undefined && (
        <Group mt="xs" gap="lg">
          <Text size="sm">
            Share price <b data-testid={`entity-price-${e.id}`}>{formatMoney(e.price_cents)}</b>{' '}
            (listed {e.listed_label} at {formatMoney(e.listing_price_cents ?? 0)}) · market value{' '}
            {formatMoneyWhole(e.market_cap_cents ?? 0)}
          </Text>
          <Sparkline values={e.prices} label="Share price" />
        </Group>
      )}
      {e.delisted_label && (
        <Text size="sm" c="dimmed">
          Taken private {e.delisted_label}
        </Text>
      )}
      <DataTable table={holders} label="Cap table" rowTestId="holder-row" empty="No shares." />
      {e.salaries.length > 0 && (
        <Text size="xs" c="dimmed" mt="xs">
          Shareholder-employees' salaries:{' '}
          {e.salaries.map((s) => `${s.name} ${formatMoneyWhole(s.cents)}/month`).join(' · ')}
        </Text>
      )}
      {e.may_list && (
        <Group mt="sm" align="end">
          <NumberInput
            label="Free float (bp of the enlarged register)"
            value={floatBp}
            onChange={(v) => setFloatBp(Number(v) || 0)}
            min={0}
            max={10000}
            step={100}
            w={240}
            data-testid={`float-${e.id}`}
          />
          <Button
            loading={list.isPending}
            onClick={() => list.mutate({ id: e.id, float_bp: floatBp })}
            data-testid={`list-${e.id}`}
          >
            Propose a listing
          </Button>
        </Group>
      )}
      {e.listed && !e.delisted_label && (
        <Group mt="sm" align="end">
          <NumberInput
            label="Placing (bp of the register)"
            value={placeBp}
            onChange={(v) => setPlaceBp(Number(v) || 0)}
            min={0}
            max={10000}
            step={100}
            w={240}
          />
          <Button
            variant="default"
            loading={place.isPending}
            onClick={() => place.mutate({ id: e.id, share_bp: placeBp })}
            data-testid={`place-${e.id}`}
          >
            Place new shares
          </Button>
        </Group>
      )}
      {error && (
        <Text size="xs" c="red">
          {error.message}
        </Text>
      )}
    </div>
  );
}

const offerHelper = createColumnHelper<GameTableFeatures, CapitalOffer>();
function offerColumns(answer: ReturnType<typeof useAnswerOffer>) {
  return offerHelper.columns([
    offerHelper.accessor('name', { header: 'From', sortFn: 'alphanumeric' }),
    offerHelper.accessor('kind', {
      header: 'Offer',
      sortFn: 'alphanumeric',
      cell: ({ getValue }) => (getValue() === 'stake' ? 'A stake' : 'To take the firm private'),
    }),
    offerHelper.accessor('price_cents', {
      header: 'Price a share',
      sortFn: 'basic',
      cell: ({ getValue }) => formatMoney(getValue()),
    }),
    offerHelper.accessor('shares', {
      header: 'Shares',
      sortFn: 'basic',
      cell: ({ getValue }) => getValue().toLocaleString('en-US'),
    }),
    offerHelper.display({
      id: 'terms',
      header: 'Terms',
      cell: ({ row }) => (
        <span>
          {row.original.seats} seats{row.original.veto ? ', a veto' : ''}
          {row.original.margin_target_bp > 0 &&
            `, margin target ${formatBpPercent(row.original.margin_target_bp)}`}
          , exit in {row.original.horizon_months} months
        </span>
      ),
    }),
    offerHelper.accessor('expires_label', { header: 'Lapses', sortFn: 'alphanumeric' }),
    offerHelper.display({
      id: 'answer',
      header: '',
      cell: ({ row }) => (
        <Group gap={4} wrap="nowrap">
          <Button
            size="compact-xs"
            loading={answer.isPending}
            onClick={() => answer.mutate({ id: row.original.id, accept: true })}
            data-testid={`accept-offer-${row.original.id}`}
          >
            Put to the partners
          </Button>
          <Button
            size="compact-xs"
            variant="default"
            loading={answer.isPending}
            onClick={() => answer.mutate({ id: row.original.id, accept: false })}
            data-testid={`decline-offer-${row.original.id}`}
          >
            Decline
          </Button>
        </Group>
      ),
    }),
  ]);
}

const investorHelper = createColumnHelper<GameTableFeatures, CapitalInvestor>();
const investorColumns = investorHelper.columns([
  investorHelper.accessor('name', { header: 'Investor', sortFn: 'alphanumeric' }),
  investorHelper.accessor('invested_label', { header: 'Invested', sortFn: 'alphanumeric' }),
  investorHelper.accessor('paid_cents', {
    header: 'Paid',
    sortFn: 'basic',
    cell: ({ getValue }) => formatMoneyWhole(getValue()),
  }),
  investorHelper.accessor('seats', { header: 'Seats', sortFn: 'basic' }),
  investorHelper.accessor('veto', {
    header: 'Veto',
    sortFn: 'basic',
    cell: ({ getValue }) => (getValue() ? 'Yes' : 'No'),
  }),
  investorHelper.accessor('margin_target_bp', {
    header: 'Margin target',
    sortFn: 'basic',
    cell: ({ getValue }) => formatBpPercent(getValue()),
  }),
  investorHelper.accessor('exit_label', { header: 'Exit', sortFn: 'alphanumeric' }),
  investorHelper.accessor('status', {
    header: 'Status',
    sortFn: 'alphanumeric',
    cell: ({ getValue }) => humanize(getValue()),
  }),
]);

const earnHelper = createColumnHelper<GameTableFeatures, CapitalEarnOut>();
const earnColumns = earnHelper.columns([
  earnHelper.accessor('name', { header: 'Partner', sortFn: 'alphanumeric' }),
  earnHelper.accessor('total_cents', {
    header: 'Earn-out',
    sortFn: 'basic',
    cell: ({ getValue }) => formatMoneyWhole(getValue()),
  }),
  earnHelper.accessor('vested_cents', {
    header: 'Vested',
    sortFn: 'basic',
    cell: ({ getValue }) => formatMoneyWhole(getValue()),
  }),
  earnHelper.accessor('unvested_cents', {
    header: 'Unvested',
    sortFn: 'basic',
    cell: ({ row }) =>
      row.original.forfeited ? 'Forfeited' : formatMoneyWhole(row.original.unvested_cents),
  }),
]);

const firmHelper = createColumnHelper<GameTableFeatures, ListedFirm>();
const firmColumns = firmHelper.columns([
  firmHelper.accessor('name', {
    header: 'Firm',
    sortFn: 'alphanumeric',
    cell: ({ row }) => (
      <span>
        {row.original.name} <span className="tst-muted">({row.original.exchange})</span>
      </span>
    ),
  }),
  firmHelper.accessor('listed_label', { header: 'Listed', sortFn: 'alphanumeric' }),
  firmHelper.accessor('offer_minor', {
    header: 'Offer',
    sortFn: 'basic',
    cell: ({ row }) => minor(row.original.offer_minor, row.original.currency),
  }),
  firmHelper.accessor('price_bp', {
    header: 'Price vs offer',
    sortFn: 'basic',
    cell: ({ row }) => (
      <span>
        {formatBpPercent(row.original.price_bp)}{' '}
        <span className="tst-muted">(peak {formatBpPercent(row.original.peak_bp)})</span>
      </span>
    ),
  }),
  firmHelper.accessor('revenue_multiple', {
    header: 'At listing',
    sortFn: 'basic',
    cell: ({ row }) =>
      [
        row.original.revenue_multiple !== null && row.original.revenue_multiple !== undefined
          ? `${formatRatio(row.original.revenue_multiple)} revenue`
          : '',
        row.original.earnings_multiple !== null && row.original.earnings_multiple !== undefined
          ? `${formatRatio(row.original.earnings_multiple)} earnings`
          : '',
      ]
        .filter(Boolean)
        .join(', ') || '—',
  }),
  firmHelper.accessor('status', {
    header: 'Standing',
    sortFn: 'alphanumeric',
    cell: ({ row }) =>
      row.original.status === 'listed'
        ? 'Listed'
        : `${humanize(row.original.status)} ${row.original.outcome_label}`,
  }),
]);

const newsHelper = createColumnHelper<GameTableFeatures, CapitalNews>();
const newsColumns = newsHelper.columns([
  newsHelper.accessor('label', { header: 'Month', sortFn: 'alphanumeric' }),
  newsHelper.accessor('text', { header: 'News', sortFn: 'alphanumeric' }),
]);

export function CapitalScreen() {
  const { slug = '' } = useParams();
  const q = useCapital(slug);
  const propose = useProposeConversion(slug);
  const answer = useAnswerOffer(slug);
  const data = q.data;
  const options = useTable({
    features: gameTableFeatures,
    columns: optionColumns(propose),
    data: data?.options ?? [],
    getRowId: (o) => `${o.route}-${o.bar}`,
  });
  const offers = useTable({
    features: gameTableFeatures,
    columns: offerColumns(answer),
    data: data?.offers ?? [],
    getRowId: (o) => String(o.id),
  });
  const investors = useTable({
    features: gameTableFeatures,
    columns: investorColumns,
    data: data?.investors ?? [],
    getRowId: (i) => String(i.id),
  });
  const earnOuts = useTable({
    features: gameTableFeatures,
    columns: earnColumns,
    data: data?.earn_outs ?? [],
    getRowId: (x) => String(x.person_id),
  });
  const firms = useTable({
    features: gameTableFeatures,
    columns: firmColumns,
    data: data?.comparables ?? [],
    getRowId: (f) => f.key,
  });
  const news = useTable({
    features: gameTableFeatures,
    columns: newsColumns,
    data: data?.news ?? [],
    getRowId: (n) => `${n.label}-${n.key}-${n.text.slice(0, 24)}`,
  });
  if (q.isError) return <LoadError title="Capital could not be read" error={q.error} />;
  if (!data) return <Loading />;
  return (
    <Stack gap="lg">
      <Title order={2}>Capital</Title>
      <div className="tst-panel">
        <h3 className="tst-ptitle">Outside capital: the routes the rules allow</h3>
        <DataTable table={options} label="Routes" rowTestId="option-row" empty="No bars." />
        {propose.error && (
          <Text size="xs" c="red">
            {propose.error.message}
          </Text>
        )}
      </div>
      {data.entities.map((e) => (
        <EntityPanel key={e.id} slug={slug} e={e} />
      ))}
      <div className="tst-panel">
        <h3 className="tst-ptitle">Offers</h3>
        <DataTable table={offers} label="Offers" rowTestId="offer-row" empty="No offers." />
        {answer.error && (
          <Text size="xs" c="red">
            {answer.error.message}
          </Text>
        )}
      </div>
      <div className="tst-panel">
        <h3 className="tst-ptitle">Investors</h3>
        <DataTable
          table={investors}
          label="Investors"
          rowTestId="investor-row"
          empty="No outside investors."
        />
      </div>
      {data.earn_outs.length > 0 && (
        <div className="tst-panel">
          <h3 className="tst-ptitle">
            <Glossed text="Partners' earn-outs" />
          </h3>
          <DataTable table={earnOuts} label="Earn-outs" rowTestId="earn-out-row" />
        </div>
      )}
      <div className="tst-panel">
        <h3 className="tst-ptitle">Listed law firms</h3>
        <DataTable
          table={firms}
          label="Listed law firms"
          rowTestId="listed-firm-row"
          empty="No law firm has listed yet."
        />
      </div>
      <div className="tst-panel">
        <h3 className="tst-ptitle">Capital-market news</h3>
        <DataTable table={news} label="News" rowTestId="capital-news-row" empty="No news yet." />
      </div>
    </Stack>
  );
}
