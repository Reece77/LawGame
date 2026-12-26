import { RunBy } from '../components/RunBy';
import { Group, SegmentedControl, Title } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { RiskBadge } from '../components/RiskBadge';
import { useTableViews } from '../hooks/useTableViews';
import { useLabelledRows } from '../hooks/useLabelledRows';
import {
  useMatterMoneyById,
  useMatters,
  type MatterRow,
  type MatterStatusFilter,
} from '../lib/api';
import { formatBpShort, formatHours, formatMoneyWhole, humanize } from '../core/lib/format';
import { usePracticeLabelsReady } from '../lib/practiceLabels';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import { Loading, LoadError } from '../core/components/ScreenState';
import { Glossed } from '../components/Term';

// Matters (spec 16): the firm's named matters. Every number is the API's, formatted here.
const helper = createColumnHelper<GameTableFeatures, MatterRow>();
const EMPTY: MatterRow[] = [];
const RISK_ORDER = { low: 0, medium: 1, high: 2 } as const;
const EMPTY_TEXT: Record<MatterStatusFilter, string> = {
  open: 'No named matter is open right now.',
  conflicted: 'No matter is waiting on a conflict.',
  closed: 'No named matter has closed yet.',
  declined: 'The firm has declined no matter.',
  all: 'The firm has had no named matters yet.',
};

export function MattersScreen() {
  const { slug = '' } = useParams();
  const [status, setStatus] = useState<MatterStatusFilter>('open');
  const matters = useMatters(slug, status);
  const { practice, ready } = usePracticeLabelsReady(slug);
  const money = useMatterMoneyById(slug);
  const columns = useMemo(
    () =>
      helper.columns([
        helper.accessor('name', {
          header: 'Matter',
          sortFn: 'alphanumeric',
          cell: ({ row }) => (
            <Link to={`/game/${slug}/matters/${row.original.id}`} data-testid="matter-link">
              <Glossed text={row.original.name} prose />
            </Link>
          ),
        }),
        helper.accessor((r) => r.client.name, {
          id: 'client',
          header: 'Client',
          sortFn: 'alphanumeric',
          cell: ({ row }) => (
            <Link to={`/game/${slug}/clients/${row.original.client.id}`}>
              {row.original.client.name}
            </Link>
          ),
        }),
        helper.accessor((r) => practice(r.practice), {
          id: 'practice',
          header: 'Practice',
          sortFn: 'alphanumeric',
        }),
        helper.accessor('kind_label', { header: 'Kind', sortFn: 'alphanumeric' }),
        helper.accessor((r) => r.lead?.name ?? '', {
          id: 'lead',
          header: 'Lead',
          sortFn: 'alphanumeric',
          cell: ({ getValue }) => getValue() || <span className="tst-muted">—</span>,
        }),
        helper.accessor((r) => r.phase ?? r.outcome ?? r.status, {
          id: 'phase',
          header: 'Phase',
          sortFn: 'alphanumeric',
          cell: ({ getValue }) => humanize(getValue()),
        }),
        helper.accessor('worked_hours', {
          header: 'Hours / budget',
          sortFn: 'basic',
          cell: ({ row }) => (
            <span className="tst-num">
              {formatHours(row.original.worked_hours)} / {formatHours(row.original.budget_hours)}
            </span>
          ),
        }),
        helper.accessor('hours_last_month', {
          header: 'Last month',
          sortFn: 'basic',
          cell: ({ getValue }) => <span className="tst-num">{formatHours(getValue())}</span>,
        }),
        helper.accessor((r) => money.get(r.id)?.wip_cents ?? r.wip_cents, {
          id: 'wip',
          header: 'WIP',
          sortFn: 'basic',
          cell: ({ getValue }) => <span className="tst-num">{formatMoneyWhole(getValue())}</span>,
        }),
        helper.accessor((r) => money.get(r.id)?.billed_cents ?? 0, {
          id: 'billed',
          header: 'Billed',
          sortFn: 'basic',
          cell: ({ getValue }) => <span className="tst-num">{formatMoneyWhole(getValue())}</span>,
        }),
        helper.accessor((r) => money.get(r.id)?.realisation_bp ?? -1, {
          id: 'realisation',
          header: 'Realisation',
          sortFn: 'basic',
          cell: ({ row }) => {
            const bp = money.get(row.original.id)?.realisation_bp;
            return bp === null || bp === undefined ? (
              <span className="tst-muted">—</span>
            ) : (
              <span className="tst-num" data-testid="realisation">
                {formatBpShort(bp)}
              </span>
            );
          },
        }),
        helper.accessor((r) => RISK_ORDER[r.risk], {
          id: 'risk',
          header: 'Risk',
          sortFn: 'basic',
          cell: ({ row }) => <RiskBadge risk={row.original.risk} notes={row.original.risk_notes} />,
        }),
        helper.accessor('due_label', { header: 'Due', enableSorting: false }),
      ]),
    [slug, practice, money],
  );
  const views = useTableViews('matters');
  const labelled = useLabelledRows(matters.data ?? EMPTY, columns);
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: labelled,
    getRowId: (r) => String(r.id),
    ...views.tableProps,
  });
  return (
    <>
      <Group justify="space-between" mb="md">
        <Title order={2}>
          <Glossed text="Matters" />
        </Title>
        <RunBy slug={slug} areas={['intake', 'risk']} />
        <SegmentedControl
          value={status}
          onChange={(v) => setStatus(v as MatterStatusFilter)}
          data={[
            { value: 'open', label: 'Open' },
            { value: 'conflicted', label: <Glossed text="Conflicted" prose /> },
            { value: 'closed', label: 'Closed' },
            { value: 'all', label: 'All' },
          ]}
          aria-label="Matter status"
        />
      </Group>
      {matters.isError ? (
        <LoadError title="The matters could not be read" error={matters.error} />
      ) : !matters.data || !ready ? (
        <Loading />
      ) : (
        <DataTable
          views={views}
          table={table}
          label="Matters"
          rowTestId="matter-row"
          empty={EMPTY_TEXT[status]}
        />
      )}
    </>
  );
}
