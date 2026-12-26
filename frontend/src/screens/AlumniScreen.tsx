import {
  Alert,
  Badge,
  Button,
  Group,
  NumberInput,
  Select,
  SimpleGrid,
  Stack,
  Text,
  Title,
} from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useState } from 'react';
import { Link, useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { Glossed } from '../components/Term';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatMoneyWhole, humanize } from '../core/lib/format';
import { useLabelledRows } from '../hooks/useLabelledRows';
import { usePracticeLabels } from '../lib/api';
import {
  useAnswerBenchOffer,
  useCareers,
  useRecallSecondee,
  useSecondAssociate,
  useStartProgramme,
  useStopProgramme,
  type Alum,
  type Careers,
  type Referral,
  type Secondment,
} from '../lib/careersApi';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';

// Alumni (spec 19; PT-M30, ADR PT-0031): where the firm's former lawyers went and what they
// send back, the alumni programme, partners in government and on the bench, secondments to
// clients, and the founder's bench offer. Every number is the API's: the screen formats, it
// never computes a game value.

const alumHelper = createColumnHelper<GameTableFeatures, Alum>();
function alumColumns(slug: string) {
  return alumHelper.columns([
    alumHelper.accessor('name', {
      header: 'Name',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <Link to={`/game/${slug}/people/${row.original.person_id}`}>{row.original.name}</Link>
      ),
    }),
    alumHelper.accessor('level', {
      header: 'Left as',
      sortFn: 'alphanumeric',
      cell: (c) => <Glossed text={humanize(c.getValue())} prose />,
    }),
    alumHelper.accessor('left_label', { header: 'Left', sortFn: 'alphanumeric' }),
    alumHelper.accessor('destination_label', {
      header: 'Went to',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <span>
          {row.original.destination_label}
          {row.original.where ? `: ${row.original.where}` : ''}{' '}
          {row.original.at_client && (
            <Badge size="xs" color="teal" variant="light">
              client
            </Badge>
          )}
        </span>
      ),
    }),
    alumHelper.accessor('affinity', {
      header: 'Regard',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{c.getValue()}</span>,
    }),
    alumHelper.accessor('referrals', {
      header: 'Referrals',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{c.getValue()}</span>,
    }),
  ]);
}

const NO_REFERRALS: Referral[] = []; // one empty list, so the rows keep their identity
const refHelper = createColumnHelper<GameTableFeatures, Referral>();
function refColumns(slug: string, practice: (key: string) => string) {
  return refHelper.columns([
    refHelper.accessor('date_label', { header: 'Month', sortFn: 'alphanumeric' }),
    refHelper.accessor('alum', { header: 'From', sortFn: 'alphanumeric' }),
    refHelper.accessor('client', {
      header: 'Client',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <Link to={`/game/${slug}/clients/${row.original.client_id}`}>{row.original.client}</Link>
      ),
    }),
    refHelper.accessor((r) => practice(r.practice), {
      id: 'practice',
      header: 'Practice',
      sortFn: 'alphanumeric',
    }),
    refHelper.accessor('new_client', {
      header: '',
      cell: (c) =>
        c.getValue() ? (
          <Badge size="xs" variant="light">
            new client
          </Badge>
        ) : null,
    }),
  ]);
}

const secHelper = createColumnHelper<GameTableFeatures, Secondment>();

function secColumns(recall: (id: number) => void, pending: boolean) {
  return secHelper.columns([
    secHelper.accessor('name', { header: 'Associate', sortFn: 'alphanumeric' }),
    secHelper.accessor('client', { header: 'Client', sortFn: 'alphanumeric' }),
    secHelper.accessor('start_label', { header: 'From', sortFn: 'alphanumeric' }),
    secHelper.accessor('end_label', { header: 'Until', sortFn: 'alphanumeric' }),
    secHelper.accessor('status', {
      header: 'Status',
      sortFn: 'alphanumeric',
      cell: ({ row }) =>
        row.original.status === 'out' ? (
          <Group gap={4} wrap="nowrap">
            <Badge size="xs" variant="light">
              out
            </Badge>
            <Button
              size="compact-xs"
              variant="default"
              loading={pending}
              onClick={() => recall(row.original.id)}
              data-testid={`recall-${row.original.id}`}
            >
              Recall
            </Button>
          </Group>
        ) : (
          <Badge size="xs" color={row.original.status === 'joined' ? 'orange' : 'gray'}>
            {row.original.status === 'joined' ? 'joined the client' : 'back'}
          </Badge>
        ),
    }),
  ]);
}

function Programme({ slug, c }: { slug: string; c: Careers }) {
  const start = useStartProgramme(slug);
  const stop = useStopProgramme(slug);
  const p = c.programme;
  if (!p) return null;
  return (
    <div className="tst-panel" data-testid="alumni-programme">
      <h3 className="tst-ptitle">Alumni programme</h3>
      <Text size="sm">
        {p.running ? `Running since ${p.since_label}.` : 'Not running.'} At the firm's size it costs{' '}
        <span className="tst-num">{formatMoneyWhole(p.cost_cents_year)}</span> a year. It keeps
        former lawyers' regard up and makes them likelier to send work.
      </Text>
      <Group mt="xs">
        {p.running ? (
          <Button
            size="xs"
            variant="default"
            loading={stop.isPending}
            onClick={() => stop.mutate()}
            data-testid="stop-programme"
          >
            Stop the programme
          </Button>
        ) : (
          <Button
            size="xs"
            loading={start.isPending}
            onClick={() => start.mutate()}
            data-testid="start-programme"
          >
            Start the programme
          </Button>
        )}
      </Group>
      {(start.error || stop.error) && (
        <Text size="xs" c="red">
          {(start.error ?? stop.error)?.message}
        </Text>
      )}
    </div>
  );
}

function Destinations({ c }: { c: Careers }) {
  return (
    <div className="tst-panel" data-testid="alumni-destinations">
      <h3 className="tst-ptitle">Where they went</h3>
      <SimpleGrid cols={4} spacing="xs">
        {c.destinations.map((d) => (
          <div key={d.destination}>
            <Text size="xs" c="dimmed">
              {d.label}
            </Text>
            <Text className="tst-num" data-testid={`dest-${d.destination}`}>
              {d.count}
            </Text>
          </div>
        ))}
      </SimpleGrid>
      <Text size="xs" c="dimmed" mt="xs">
        <span className="tst-num" data-testid="referral-total">
          {c.referral_total}
        </span>{' '}
        referrals in all.
      </Text>
    </div>
  );
}

function SecondmentForm({ slug, c }: { slug: string; c: Careers }) {
  const second = useSecondAssociate(slug);
  const [person, setPerson] = useState<string | null>(null);
  const [client, setClient] = useState<string | null>(null);
  const [months, setMonths] = useState<number>(c.min_months || 6);
  const full = c.seconded_now >= c.secondment_cap;
  return (
    <Stack gap={6}>
      <Text size="sm">
        <Glossed
          prose
          text="An associate on secondment works in the client's legal team: no billable hours for the firm while out, but the client's regard rises and they learn its business."
        />{' '}
        <span className="tst-num">{c.seconded_now}</span> of at most{' '}
        <span className="tst-num">{c.secondment_cap}</span> out now.
      </Text>
      <Group align="end" gap="xs">
        <Select
          label="Associate"
          size="xs"
          searchable
          data={c.secondable.map((o) => ({ value: String(o.id), label: o.name }))}
          value={person}
          onChange={setPerson}
          data-testid="second-person"
        />
        <Select
          label="Client"
          size="xs"
          searchable
          data={c.clients.map((o) => ({ value: String(o.id), label: o.name }))}
          value={client}
          onChange={setClient}
          data-testid="second-client"
        />
        <NumberInput
          label="Months"
          size="xs"
          w={90}
          min={c.min_months}
          max={c.max_months}
          value={months}
          onChange={(v) => setMonths(Number(v))}
          data-testid="second-months"
        />
        <Button
          size="xs"
          disabled={!person || !client || full}
          loading={second.isPending}
          onClick={() =>
            second.mutate({ person_id: Number(person), client_id: Number(client), months })
          }
          data-testid="second-submit"
        >
          Second
        </Button>
        {full && (
          <Text size="xs" c="dimmed" data-testid="second-reason">
            The firm already has {c.seconded_now} of its {c.secondment_cap} secondments out.
          </Text>
        )}
      </Group>
      {second.error && (
        <Text size="xs" c="red" data-testid="second-error">
          {second.error.message}
        </Text>
      )}
    </Stack>
  );
}

function BenchOffer({ slug, c }: { slug: string; c: Careers }) {
  const answer = useAnswerBenchOffer(slug);
  const o = c.bench_offer;
  if (!o) return null;
  return (
    <Alert color="grape" title={`A seat on the ${o.court}`} data-testid="bench-offer">
      <Text size="sm">
        You have been offered appointment as a judge, open until {o.expires_label}. Accepting hands
        the firm to your named successor and ends your career at the firm, with a lasting legacy.{' '}
        {o.can_accept
          ? `${o.successor} would succeed you.`
          : 'Name a successor (an equity partner) on the Family screen before accepting.'}
      </Text>
      <Group mt="xs">
        <Button
          size="xs"
          color="grape"
          disabled={!o.can_accept}
          loading={answer.isPending}
          onClick={() => answer.mutate({ offerId: o.id, accept: true })}
          data-testid="accept-bench"
        >
          Accept the seat
        </Button>
        <Button
          size="xs"
          variant="default"
          loading={answer.isPending}
          onClick={() => answer.mutate({ offerId: o.id, accept: false })}
          data-testid="decline-bench"
        >
          Decline
        </Button>
      </Group>
      {answer.error && (
        <Text size="xs" c="red">
          {answer.error.message}
        </Text>
      )}
    </Alert>
  );
}

function PublicService({ c }: { c: Careers }) {
  if (c.posts.length === 0 && c.appointments.length === 0) return null;
  return (
    <div className="tst-panel" data-testid="public-service">
      <h3 className="tst-ptitle">Government and the bench</h3>
      <Stack gap={4}>
        {c.posts.map((p) => (
          <Text size="sm" key={`post-${p.person_id}-${p.end_label}`}>
            {p.name}: {p.agency} ({humanize(p.status)}, until {p.end_label})
          </Text>
        ))}
        {c.appointments.map((a) => (
          <Text size="sm" key={`judge-${a.person_id}`}>
            {a.name}: judge of the {a.court} from {a.sits_label}
            {a.founder ? ' (the founder)' : ''}. Recuses from the firm's cases.
          </Text>
        ))}
      </Stack>
    </div>
  );
}

export function AlumniScreen() {
  const { slug = '' } = useParams();
  const q = useCareers(slug);
  const recall = useRecallSecondee(slug);
  const practice = usePracticeLabels(slug);
  const data = q.data;
  const alumni = useTable({
    features: gameTableFeatures,
    columns: alumColumns(slug),
    data: data?.alumni ?? [],
    getRowId: (r) => String(r.person_id),
  });
  const labelled = useLabelledRows(data?.referrals ?? NO_REFERRALS, practice);
  const referrals = useTable({
    features: gameTableFeatures,
    columns: refColumns(slug, practice),
    data: labelled,
    getRowId: (r) => `${r.date_label}-${r.alum}-${r.client_id}-${r.practice}`,
  });
  const secondments = useTable({
    features: gameTableFeatures,
    columns: secColumns((id) => recall.mutate(id), recall.isPending),
    data: data?.secondments ?? [],
    getRowId: (r) => String(r.id),
  });
  if (q.isError) return <LoadError title="The alumni could not be read" error={q.error} />;
  if (!data) return <Loading />;
  if (!data.on)
    return (
      <Stack gap="lg">
        <Title order={2}>Alumni</Title>
        <Text c="dimmed">Careers after the firm are not in this game.</Text>
      </Stack>
    );
  return (
    <Stack gap="lg">
      <Title order={2}>Alumni</Title>
      <BenchOffer slug={slug} c={data} />
      <SimpleGrid cols={{ base: 1, md: 2 }}>
        <Destinations c={data} />
        <Programme slug={slug} c={data} />
      </SimpleGrid>
      <PublicService c={data} />
      <div className="tst-panel">
        <h3 className="tst-ptitle">Recent referrals</h3>
        <DataTable
          table={referrals}
          label="Referrals"
          rowTestId="referral-row"
          empty="No alum has sent work yet."
        />
      </div>
      <div className="tst-panel" data-testid="secondments">
        <h3 className="tst-ptitle">
          <Glossed text="Secondments" />
        </h3>
        <SecondmentForm slug={slug} c={data} />
        <DataTable
          table={secondments}
          label="Secondments"
          rowTestId="secondment-row"
          empty="No secondments."
        />
      </div>
      <div className="tst-panel">
        <h3 className="tst-ptitle">Former lawyers</h3>
        <DataTable table={alumni} label="Alumni" rowTestId="alum-row" empty="No alumni yet." />
      </div>
    </Stack>
  );
}
