import { Alert, Badge, Button, Group, Select, Stack, Table, Text, Title } from '@mantine/core';
import { useState } from 'react';
import {
  useCloseCentre,
  useCompetitors,
  useOpenCentre,
  useOutsourceMatter,
  usePracticeLabels,
  useRecallMatter,
} from '../lib/api';
import { formatBpShort, formatMoneyWhole, humanize } from '../core/lib/format';
import { formatTenths } from '../lib/units';
import { LoadError } from '../core/components/ScreenState';
import { Glossed } from '../components/Term';

// PT-M25 (ADR PT-0027): the competitors that are not law firms, on the Market screen: the Big
// Four's legal arms (where they practise, panels they sit on, the firm's clients their networks
// audit), ALSPs' share of clients' outside spend, the providers and the firm's own centre.
// Every number is the API's.
export function CompetitorsPanel({ slug }: { slug: string }) {
  const view = useCompetitors(slug);
  const open = useOpenCentre(slug);
  const close = useCloseCentre(slug);
  const practice = usePracticeLabels(slug);
  const [city, setCity] = useState<string | null>(null);
  const c = view.data;
  if (view.isError)
    return <LoadError title="The other competitors could not be read" error={view.error} />;
  if (!c || !c.on) return null;
  return (
    <div className="tst-panel" data-testid="competitors">
      <Title order={4} mb="xs">
        Other competitors
      </Title>
      <Text size="sm" mb="xs" data-testid="alsp-share">
        <Glossed
          prose
          text={`ALSPs take ${formatBpShort(c.alsp_share_bp)} of clients' outside legal spend.`}
        />
      </Text>
      <Table>
        <Table.Thead>
          <Table.Tr>
            <Table.Th>
              <Glossed text="Big Four arm" />
            </Table.Th>
            <Table.Th>Practises in</Table.Th>
            <Table.Th>Strong in</Table.Th>
            <Table.Th>
              <Glossed text="Panels" />
            </Table.Th>
            <Table.Th>Our clients it audits</Table.Th>
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {c.big_four.map((a) => (
            <Table.Tr key={a.key} data-testid="arm-row">
              <Table.Td>{a.name}</Table.Td>
              <Table.Td>{a.regions.length ? a.regions.map(humanize).join(', ') : '-'}</Table.Td>
              <Table.Td>{a.strong.map(practice).join(', ')}</Table.Td>
              <Table.Td className="tst-num">{a.seats}</Table.Td>
              <Table.Td className="tst-num">{a.clients_audited}</Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
      <Title order={5} mt="md" mb="xs">
        Our own centre
      </Title>
      {(open.error || close.error) && (
        <Alert color="red" data-testid="centre-error">
          {(open.error ?? close.error)?.message}
        </Alert>
      )}
      {c.centre ? (
        <Group data-testid="centre">
          <Text size="sm">
            {c.centre.label}: {c.centre.open ? 'working' : `opens ${c.centre.opened_label}`}, room
            for {formatTenths(c.centre.capacity_tenths)} a month,{' '}
            {formatTenths(c.centre.used_tenths)} used last month.
          </Text>
          <Button size="xs" variant="light" color="red" onClick={() => close.mutate(undefined)}>
            Close it
          </Button>
        </Group>
      ) : (
        <Group>
          <Select
            size="xs"
            placeholder="City"
            data-testid="centre-city"
            value={city}
            onChange={setCity}
            data={c.centre_cities.map((x) => ({
              value: x.key,
              label: `${x.label}: ${formatMoneyWhole(x.capex_cents)} to build, pay ${formatBpShort(x.pay_bp)} of a junior's rate`,
            }))}
          />
          <Button
            size="xs"
            disabled={!city}
            loading={open.isPending}
            data-testid="open-centre"
            onClick={() => city && open.mutate(city)}
          >
            Build it
          </Button>
        </Group>
      )}
    </div>
  );
}

// PT-M25: the Matter screen's outsourcing control: send the matter's exposed tasks (document
// review, research, diligence) to an ALSP, an offshore centre or the firm's own centre.
export function OutsourcePanel({ slug, matterId }: { slug: string; matterId: number }) {
  const view = useCompetitors(slug);
  const send = useOutsourceMatter(slug);
  const recall = useRecallMatter(slug);
  const [provider, setProvider] = useState<string | null>(null);
  const c = view.data;
  if (!c || !c.on) return null;
  const mine = c.outsourced.find((o) => o.matter_id === matterId);
  const options = [
    ...(c.centre ? [{ value: 'centre', label: `Own centre (${c.centre.label})` }] : []),
    ...c.providers
      .filter((p) => p.available)
      .map((p) => ({
        value: p.key,
        label: `${p.name} (${humanize(p.kind)}): ${formatBpShort(p.cost_bp)} of a junior's rate, starts in ${p.lead_months} months`,
      })),
  ];
  const error = send.error ?? recall.error;
  return (
    <Stack gap={4} data-testid="outsourcing">
      <Title order={5}>Exposed work</Title>
      {error && (
        <Alert color="red" data-testid="outsource-error">
          {error.message}
        </Alert>
      )}
      {mine ? (
        <Group>
          <Badge variant="light" data-testid="outsourced-to">
            {mine.provider_name}
          </Badge>
          <Text size="sm">
            {mine.started
              ? `${formatTenths(mine.tenths)} last month, ${formatMoneyWhole(mine.cost_cents)}`
              : 'starting soon'}
            {mine.errors > 0 && `, ${mine.errors} quality slips`}
          </Text>
          <Button size="xs" variant="light" onClick={() => recall.mutate(matterId)}>
            Bring it back
          </Button>
        </Group>
      ) : (
        <Group>
          <Select
            size="xs"
            placeholder="Provider"
            data-testid="outsource-provider"
            value={provider}
            onChange={setProvider}
            data={options}
          />
          <Button
            size="xs"
            disabled={!provider}
            loading={send.isPending}
            data-testid="outsource"
            onClick={() => provider && send.mutate({ matterId, provider })}
          >
            Outsource
          </Button>
        </Group>
      )}
    </Stack>
  );
}
