import { Stack, Text, TextInput, Title } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useMemo, useState } from 'react';
import { DataTable } from '../components/DataTable';
import { Term } from '../components/Term';
import { Loading, LoadError } from '../core/components/ScreenState';
import { useGlossary, type GlossaryTerm } from '../lib/glossary';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';

// PT-M30c sub-task 2: every glossary term and its definition, searchable. The same definitions
// open wherever a term appears on a screen (a dotted underline).

const helper = createColumnHelper<GameTableFeatures, GlossaryTerm>();

export function GlossaryScreen() {
  const glossary = useGlossary();
  const [filter, setFilter] = useState('');
  const rows = useMemo(() => {
    const words = filter.trim().toLowerCase();
    const all = [...(glossary.data ?? [])].sort((a, b) => a.term.localeCompare(b.term));
    return words ? all.filter((t) => `${t.term} ${t.text}`.toLowerCase().includes(words)) : all;
  }, [glossary.data, filter]);
  const columns = useMemo(
    () =>
      helper.columns([
        helper.accessor('term', {
          id: 'term',
          header: () => 'Term',
          cell: ({ row }) => <Term id={row.original.id}>{row.original.term}</Term>,
        }),
        helper.accessor('text', {
          id: 'text',
          header: () => 'What it means',
          enableSorting: false,
        }),
      ]),
    [],
  );
  const table = useTable({ features: gameTableFeatures, columns, data: rows });
  return (
    <Stack>
      <Title order={2}>Glossary</Title>
      <Text size="sm" c="dimmed">
        The terms the screens use, in plain words. Wherever one appears it is underlined with dots:
        point at it, or move to it with the keyboard, to read its definition here.
      </Text>
      <TextInput
        label="Find a term"
        placeholder="PEP, WIP, lockstep…"
        value={filter}
        onChange={(e) => setFilter(e.currentTarget.value)}
        maw={360}
        data-testid="glossary-filter"
      />
      {glossary.isPending ? (
        <Loading />
      ) : glossary.isError ? (
        <LoadError title="The glossary could not be loaded" error={glossary.error} />
      ) : (
        <DataTable
          table={table}
          label="Glossary"
          rowTestId="glossary-row"
          empty="No term matches."
        />
      )}
    </Stack>
  );
}
