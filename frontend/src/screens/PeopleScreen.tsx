import { Badge, Group, TextInput, Title } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router';
import { AttributeRange } from '../core/components/AttributeRange';
import { Loading, LoadError } from '../core/components/ScreenState';
import { rangeText } from '../core/lib/attr';
import { DataTable } from '../components/DataTable';
import { Glossed } from '../components/Term';
import { StrainBar } from '../components/StrainBar';
import { useTableViews } from '../hooks/useTableViews';
import { useLabelledRows } from '../hooks/useLabelledRows';
import { usePeople, type PersonRow } from '../lib/api';
import { usePracticeLabelsReady } from '../lib/practiceLabels';
import { formatHours, formatWhole, humanize } from '../core/lib/format';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';

// The squad (spec 16): level, practice, ability and potential as the firm sees them, the
// familiarity grid, strain and morale (PT-M1b). Hours and utilisation arrive with matters
// (PT-M3a). PT-M30c: the shared DataTable (sortable headers, saved column views, windowing).
const helper = createColumnHelper<GameTableFeatures, PersonRow>();

// Sort keys only: a revealed range sorts by its midpoint, unknown values last.
const mid = (r: { lo: number; hi: number }) => r.lo + r.hi;

function familiarityColumns(sample: PersonRow | undefined) {
  return (sample?.familiarity ?? []).map((fam, index) =>
    helper.accessor((r) => (r.familiarity[index] ? mid(r.familiarity[index]) : -1), {
      id: `fam_${fam.practice}`,
      header: () => (
        <abbr title={fam.label} aria-label={fam.label}>
          {fam.short_label}
        </abbr>
      ),
      sortFn: 'basic',
      cell: ({ row }) => {
        const f = row.original.familiarity[index];
        return f ? <AttributeRange range={f} label={`${row.original.name}, ${f.label}`} /> : null;
      },
    }),
  );
}

function baseColumns(practice: (key: string) => string) {
  return helper.columns([
    helper.accessor('name', {
      header: 'Name',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <>
          <Link to={`${row.original.id}`}>{row.original.name}</Link>
          {row.original.is_founder && (
            <Badge size="xs" ml={6} variant="light">
              You
            </Badge>
          )}
        </>
      ),
    }),
    helper.accessor((r) => humanize(r.level), {
      id: 'level',
      header: 'Level',
      sortFn: 'alphanumeric',
      cell: ({ getValue }) => <Glossed text={getValue()} prose />,
    }),
    helper.accessor('role_label', { id: 'role', header: 'Role', sortFn: 'alphanumeric' }),
    helper.accessor((r) => (r.practice ? practice(r.practice) : ''), {
      id: 'practice',
      header: 'Practice',
      sortFn: 'alphanumeric',
      cell: ({ getValue }) => getValue() || <span className="tst-muted">—</span>,
    }),
    helper.accessor('age', {
      header: 'Age',
      sortFn: 'basic',
      cell: ({ getValue }) => <span className="tst-num">{getValue()}</span>,
    }),
    helper.accessor((r) => mid(r.ability), {
      id: 'ability',
      header: 'Ability',
      sortFn: 'basic',
      cell: ({ row }) => <span className="tst-num">{rangeText(row.original.ability)}</span>,
    }),
    helper.accessor('potential', { header: 'Potential', sortFn: 'alphanumeric' }),
    helper.accessor((r) => r.strain ?? -1, {
      id: 'strain',
      header: 'Strain',
      sortFn: 'basic',
      cell: ({ row }) =>
        row.original.strain == null ? (
          '—'
        ) : (
          <StrainBar
            strain={row.original.strain}
            burntOut={row.original.burnt_out ?? false}
            compact
          />
        ),
    }),
    helper.accessor((r) => r.morale ?? -1, {
      id: 'morale',
      header: 'Morale',
      sortFn: 'basic',
      cell: ({ row }) => (
        <span className="tst-num">
          {row.original.morale == null ? '—' : formatWhole(row.original.morale)}
        </span>
      ),
    }),
    helper.accessor((r) => r.pro_bono_hours ?? -1, {
      id: 'pro_bono',
      header: 'Pro bono this year',
      sortFn: 'basic',
      cell: ({ row }) => (
        <span className="tst-num">
          {row.original.pro_bono_hours == null ? '—' : formatHours(row.original.pro_bono_hours)}
        </span>
      ),
    }),
  ]);
}

export function PeopleScreen() {
  const { slug = '' } = useParams();
  const people = usePeople(slug);
  const { practice, ready } = usePracticeLabelsReady(slug);
  if (people.isError)
    return <LoadError title="The people could not be read" error={people.error} />;
  if (!people.data || !ready) return <Loading />;
  return <PeopleTable practice={practice} data={people.data} />;
}

function PeopleTable({ practice, data }: { practice: (key: string) => string; data: PersonRow[] }) {
  const [filter, setFilter] = useState('');
  const sample = data[0];
  const practices = (sample?.familiarity ?? []).map((f) => f.practice).join(',');
  // Columns stay stable while the practice list does (TanStack Table v9's rule).
  const columns = useMemo(
    () => helper.columns([...baseColumns(practice), ...familiarityColumns(sample)]),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [practices, practice],
  );
  const needle = filter.trim().toLowerCase();
  const rows = useMemo(
    () =>
      needle
        ? data.filter((p) =>
            [p.name, p.role_label, humanize(p.level), p.practice ? practice(p.practice) : '']
              .join(' ')
              .toLowerCase()
              .includes(needle),
          )
        : data,
    [data, needle, practice],
  );
  const views = useTableViews('people');
  const labelled = useLabelledRows(rows, columns);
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
        <Title order={2}>People</Title>
        <TextInput
          size="xs"
          placeholder="Filter by name, level, role or practice"
          aria-label="Filter people"
          value={filter}
          onChange={(e) => setFilter(e.currentTarget.value)}
          w={280}
        />
      </Group>
      <div data-testid="people-table">
        <DataTable
          views={views}
          table={table}
          label="People"
          rowTestId="people-row"
          empty={
            needle
              ? 'Nobody matches the filter.'
              : 'Nobody works at the firm: hire from the Recruitment screen.'
          }
        />
      </div>
    </>
  );
}
