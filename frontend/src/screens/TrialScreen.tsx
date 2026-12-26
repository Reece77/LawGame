import { Alert, Badge, Button, Group, Stack, Table, Text, Title } from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { Link, useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { humanize } from '../core/lib/format';
import { Loading, LoadError } from '../core/components/ScreenState';
import {
  useMeta,
  useTrial,
  useTrialAction,
  useTrials,
  type Trial,
  type TrialStep,
} from '../lib/api';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';

// Trial weeks (PT-M30a; ADR PT-0032; spec 16): a case listed for trial plays as five steps
// (openings, each side's witnesses, the experts, closings). The player plays each step with an
// approach, or leaves the rest to the lead. Every word and number is the API's: the screen
// never computes a game value, and no hidden value (the merit, a step's swing) is shown.

type TrialRow = NonNullable<ReturnType<typeof useTrials>['data']>[number];
const helper = createColumnHelper<GameTableFeatures, TrialRow>();

function trialColumns(slug: string) {
  return helper.columns([
    helper.accessor('matter', {
      header: 'Matter',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <Link to={`/game/${slug}/trials/${row.original.matter_id}`}>{row.original.matter}</Link>
      ),
    }),
    helper.accessor('listed_label', { header: 'Listed', sortFn: 'alphanumeric' }),
    helper.accessor('status', {
      header: 'Status',
      sortFn: 'alphanumeric',
      cell: ({ row }) => humanize(row.original.result ?? row.original.status),
    }),
  ]);
}

export function TrialsScreen() {
  const { slug = '' } = useParams();
  const trials = useTrials(slug);
  const meta = useMeta();
  const table = useTable({
    features: gameTableFeatures,
    columns: trialColumns(slug),
    data: trials.data ?? [],
    getRowId: (r) => String(r.matter_id),
  });
  if (trials.isError)
    return <LoadError title="The trials could not be read" error={trials.error} />;
  if (!trials.data) return <Loading />;
  return (
    <Stack>
      <Title order={2}>Trials</Title>
      {meta.data && !meta.data.trials && (
        <Alert color="gray" data-testid="trials-off">
          Trial weeks are switched off in this game. Cases still settle or go to judgment: answer
          settlement offers on each matter&apos;s page, and read the result in the Inbox.
        </Alert>
      )}
      <div className="tst-panel">
        <DataTable
          table={table}
          label="Trials"
          rowTestId="trial-row"
          empty="No trials yet: a case is listed for trial when it does not settle."
        />
      </div>
    </Stack>
  );
}

function wentColor(went: TrialStep['went']): string {
  return went === 'well' ? 'teal' : went === 'badly' ? 'red' : 'gray';
}

function StepRow({ s }: { s: TrialStep }) {
  return (
    <Table.Tr data-testid="trial-step">
      <Table.Td>{s.label}</Table.Td>
      <Table.Td>
        {s.played ? (
          <>
            {humanize(s.approach ?? '')}
            {s.by_lead && <span className="tst-muted"> (the lead)</span>}
          </>
        ) : (
          <span className="tst-muted">to come</span>
        )}
      </Table.Td>
      <Table.Td>
        {s.went && (
          <Badge size="sm" variant="light" color={wentColor(s.went)}>
            went {s.went}
          </Badge>
        )}
      </Table.Td>
      <Table.Td>
        {s.rulings.map((r, i) => (
          <Text key={i} size="xs" data-testid="trial-ruling">
            {humanize(r.subject)} by {r.movant === 'firm' ? 'us' : 'the other side'}:{' '}
            {r.granted ? 'granted' : 'refused'}
          </Text>
        ))}
      </Table.Td>
    </Table.Tr>
  );
}

function Verdict({ t }: { t: Trial }) {
  if (!t.result) return null;
  const color = t.result === 'won' ? 'teal' : t.result === 'lost' ? 'red' : 'blue';
  return (
    <Alert color={color} title="The result" data-testid="trial-verdict">
      {t.status === 'settled' ? 'Settled before the verdict.' : `The case was ${t.result}.`}
    </Alert>
  );
}

export function TrialScreen() {
  const { slug = '', matterId = '0' } = useParams();
  const id = Number(matterId);
  const trial = useTrial(slug, id);
  const action = useTrialAction(slug, id);
  if (trial.isError) return <LoadError title="The trial could not be read" error={trial.error} />;
  if (!trial.data) return <Loading />;
  const t = trial.data;
  return (
    <Stack gap="lg">
      <div>
        <Group gap="xs">
          <Title order={2} data-testid="trial-name">
            Trial: {t.matter}
          </Title>
          <Badge variant="light" data-testid="trial-status">
            {humanize(t.result ?? t.status)}
          </Badge>
        </Group>
        <Text c="dimmed" size="sm">
          <Link to={`/game/${slug}/matters/${t.matter_id}`}>{t.client}</Link> · for the {t.side} ·
          listed {t.listed_label} for <span className="tst-num">{t.days}</span> court days
          {t.court && ` · ${t.court}`}
          {t.judge && ` · ${t.judge}`}
          {t.lead && ` · led by ${t.lead}`}
        </Text>
      </div>
      {action.error && (
        <Alert
          color="red"
          title="That can't be done"
          withCloseButton
          onClose={() => action.reset()}
          data-testid="trial-error"
        >
          {action.error.message}
        </Alert>
      )}
      <div className="tst-panel" data-testid="trial-steps">
        <Table>
          <Table.Thead>
            <Table.Tr>
              <Table.Th>Step</Table.Th>
              <Table.Th>Approach</Table.Th>
              <Table.Th>How it went</Table.Th>
              <Table.Th>Rulings</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {t.steps.map((s) => (
              <StepRow key={s.key} s={s} />
            ))}
          </Table.Tbody>
        </Table>
      </div>
      {t.can_step && t.next_step && (
        <Group data-testid="trial-actions">
          <Text size="sm">
            Next: {t.steps.find((s) => s.key === t.next_step)?.label ?? humanize(t.next_step)}
          </Text>
          <Button
            size="xs"
            loading={action.isPending}
            onClick={() => action.mutate({ kind: 'step', approach: 'steady' })}
          >
            Play it steady
          </Button>
          <Button
            size="xs"
            color="orange"
            loading={action.isPending}
            onClick={() => action.mutate({ kind: 'step', approach: 'press' })}
          >
            Press hard
          </Button>
          <Button
            size="xs"
            variant="default"
            loading={action.isPending}
            onClick={() => action.mutate({ kind: 'delegate' })}
          >
            Leave it to the lead
          </Button>
        </Group>
      )}
      {t.delegated && !t.result && (
        <Text size="sm" c="dimmed" data-testid="trial-delegated">
          The lead plays the rest of the trial next month.
        </Text>
      )}
      <Verdict t={t} />
    </Stack>
  );
}
