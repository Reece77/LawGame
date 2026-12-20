import { Anchor, Stack, Table, Text, Title } from '@mantine/core';
import { Link } from 'react-router';
import { Loading, LoadError } from '../core/components/ScreenState';
import { humanize } from '../core/lib/format';
import { useSaves } from '../lib/api';

export function SavesScreen() {
  const saves = useSaves();
  return (
    <Stack maw={720} mx="auto" mt={80} gap="md">
      <Title order={2}>Saves</Title>
      {saves.isError ? (
        <LoadError title="The saves could not be listed" error={saves.error} />
      ) : !saves.data ? (
        <Loading />
      ) : saves.data.length === 0 ? (
        <Text c="dimmed">No saves yet: start a new game from the main menu.</Text>
      ) : (
        <Table striped highlightOnHover>
          <Table.Thead>
            <Table.Tr>
              <Table.Th>Firm</Table.Th>
              <Table.Th>Save</Table.Th>
              <Table.Th>Date</Table.Th>
              <Table.Th>State</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {saves.data.map((s) => (
              <Table.Tr key={s.slug}>
                <Table.Td>
                  <Anchor component={Link} to={`/game/${s.slug}`}>
                    {s.firm_name}
                  </Anchor>
                </Table.Td>
                {/* The playtest (issue 70, A-17): firms can share a name; the save's own name tells
                    them apart */}
                <Table.Td c="dimmed" data-testid="save-name">
                  {s.name === s.slug ? s.name : `${s.name} (${s.slug})`}
                </Table.Td>
                <Table.Td>{s.date_label}</Table.Td>
                <Table.Td>{humanize(s.game_state)}</Table.Td>
              </Table.Tr>
            ))}
          </Table.Tbody>
        </Table>
      )}
      <Anchor component={Link} to="/">
        Back
      </Anchor>
    </Stack>
  );
}
