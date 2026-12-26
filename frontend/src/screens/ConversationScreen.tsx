import {
  Alert,
  Badge,
  Button,
  Card,
  Chip,
  Group,
  List,
  SimpleGrid,
  Stack,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useState } from 'react';
import { useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { Glossed } from '../components/Term';
import { Loading, LoadError } from '../core/components/ScreenState';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import {
  useClassifyAnswer,
  useHoldTalk,
  useTalkPreview,
  useTalks,
  type HeldTalk,
  type TalkKey,
  type TalkPreview,
  type TalkSubject,
} from '../lib/talksApi';

// Conversations (PT-M28; ADR PT-0029): who, what is at stake (public facts), the moves the
// kind offers and each answer's visible reaction, worded by the API from the published table
// only. The player picks moves (or types an answer the optional LLM maps to moves); the engine
// decides the effect. No hidden value and no outcome reaches this screen.

const REACTION_COLOR: Record<string, string> = {
  strong: 'teal',
  warm: 'green',
  level: 'gray',
  cool: 'orange',
  cold: 'red',
};

const REACTION_WORD: Record<string, string> = {
  strong: 'very well',
  warm: 'well',
  level: 'evenly',
  cool: 'coolly',
  cold: 'badly',
};

const reactionBadge = (r: string) => (
  <Badge color={REACTION_COLOR[r] ?? 'gray'} variant="light" data-testid="reaction">
    {r}
  </Badge>
);

const subjectHelper = createColumnHelper<GameTableFeatures, TalkSubject>();
const heldHelper = createColumnHelper<GameTableFeatures, HeldTalk>();
const heldColumns = heldHelper.columns([
  heldHelper.accessor('month', { header: 'Month' }),
  heldHelper.accessor('label', { header: 'Conversation' }),
  heldHelper.accessor('moves', {
    header: 'Moves',
    cell: (c) => Array.from(new Set(c.getValue())).join(', '),
  }),
  heldHelper.accessor('counts', { header: 'Counts toward' }),
  heldHelper.accessor('delegated', {
    header: 'Held by',
    cell: (c) => (c.getValue() ? 'Executive committee' : 'You'),
  }),
]);

function Available({ talks, onOpen }: { talks: TalkSubject[]; onOpen: (t: TalkKey) => void }) {
  const columns = subjectHelper.columns([
    subjectHelper.accessor('label', { header: 'Conversation' }),
    subjectHelper.accessor('title', { header: 'Subject' }),
    subjectHelper.accessor('counterpart', { header: 'With' }),
    subjectHelper.display({
      id: 'open',
      header: '',
      cell: (c) => (
        <Button
          size="compact-xs"
          data-testid="open-talk"
          onClick={() =>
            onOpen({ kind: c.row.original.kind, subject_id: c.row.original.subject_id })
          }
        >
          Open
        </Button>
      ),
    }),
  ]);
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: talks,
    getRowId: (r) => `${r.kind}-${r.subject_id}`,
  });
  return (
    <DataTable
      table={table}
      label="Conversations you can hold"
      rowTestId="talk-row"
      empty="Nothing to talk about this month."
    />
  );
}

function Prompts({ view }: { view: TalkPreview }) {
  return (
    <Stack gap="xs">
      {view.prompts.map((p, i) => {
        const answer = view.answers[i];
        return (
          <Card key={p.n} withBorder p="xs" data-testid="prompt">
            <Group justify="space-between">
              <Text fw={600} size="sm">
                {p.title}
                {p.asked_by ? ` (${p.asked_by})` : ''}
              </Text>
              {answer ? reactionBadge(answer.reaction) : null}
            </Group>
            <Text size="sm">{p.text}</Text>
            {answer ? (
              <Text size="xs" c="dimmed">
                You:{' '}
                {answer.moves
                  .map((m) => view.moves.find((x) => x.key === m)?.label ?? m)
                  .join(', ')}
              </Text>
            ) : null}
          </Card>
        );
      })}
    </Stack>
  );
}

function Conversation({
  slug,
  talk,
  onClose,
  onHeld,
}: {
  slug: string;
  talk: TalkKey;
  onClose: () => void;
  onHeld: (view: TalkPreview) => void;
}) {
  const [rounds, setRounds] = useState<string[][]>([]);
  const [picked, setPicked] = useState<string[]>([]);
  const [typed, setTyped] = useState('');
  const preview = useTalkPreview(slug, talk, rounds);
  const hold = useHoldTalk(slug);
  const classify = useClassifyAnswer(slug);
  const view = preview.data;
  if (preview.isError)
    return <LoadError title="The conversation could not be read" error={preview.error} />;
  if (!view) return <Loading label="Loading the conversation" />;
  const next = view.prompts[view.answers.length];
  return (
    <Card withBorder data-testid="conversation">
      <Stack gap="sm">
        <Group justify="space-between">
          <Title order={4} data-testid="talk-title">
            {view.title}
          </Title>
          <Group gap="xs">
            <Text size="sm">Reaction so far</Text>
            {reactionBadge(view.reaction)}
          </Group>
        </Group>
        <Text size="sm">With {view.counterpart}</Text>
        <List size="sm" data-testid="talk-facts">
          {view.facts.map((f) => (
            <List.Item key={f}>{f}</List.Item>
          ))}
        </List>
        <Text size="xs" c="dimmed" data-testid="talk-stakes">
          <Glossed text={`${view.counts} ${view.amounts}`} prose />
        </Text>
        <Prompts view={view} />
        {next ? (
          <Stack gap="xs" data-testid="answer">
            <Text size="sm">
              Answer “{next.title}” with up to {view.max_moves} moves:
            </Text>
            <Chip.Group
              multiple
              value={picked}
              onChange={(v) => setPicked(v.slice(0, view.max_moves))}
            >
              <Group gap="xs">
                {view.moves.map((m) => (
                  <Chip key={m.key} value={m.key} size="xs" data-testid={`move-${m.key}`}>
                    {m.label}
                  </Chip>
                ))}
              </Group>
            </Chip.Group>
            <Group gap="xs" align="end">
              <TextInput
                size="xs"
                label="Or say it in your own words"
                value={typed}
                onChange={(e) => setTyped(e.currentTarget.value)}
                style={{ flex: 1 }}
              />
              <Button
                size="xs"
                variant="default"
                disabled={!typed.trim() || classify.isPending}
                onClick={() =>
                  classify.mutate(
                    { ...talk, rounds, text: typed },
                    { onSuccess: (r) => setPicked(r.moves) },
                  )
                }
              >
                Suggest moves
              </Button>
            </Group>
            {classify.data && classify.data.moves.length === 0 ? (
              <Text size="xs" c="dimmed">
                No moves suggested: pick them from the buttons.
              </Text>
            ) : null}
            <Group>
              <Button
                size="xs"
                data-testid="give-answer"
                disabled={picked.length === 0}
                onClick={() => {
                  setRounds([...rounds, picked]);
                  setPicked([]);
                  setTyped('');
                }}
              >
                Answer
              </Button>
            </Group>
          </Stack>
        ) : null}
        {hold.error ? <Alert color="red">{hold.error.message}</Alert> : null}
        <Group>
          <Button
            data-testid="hold-talk"
            disabled={!view.complete || hold.isPending}
            onClick={() => hold.mutate({ ...talk, rounds }, { onSuccess: () => onHeld(view) })}
          >
            Finish the conversation
          </Button>
          <Button variant="default" onClick={onClose}>
            Leave it
          </Button>
          {!view.complete && (
            <Text size="xs" c="dimmed" data-testid="hold-reason">
              Answer every question before you finish.
            </Text>
          )}
        </Group>
      </Stack>
    </Card>
  );
}

export function ConversationScreen() {
  const { slug = '' } = useParams();
  const talks = useTalks(slug);
  const [open, setOpen] = useState<TalkKey | null>(null);
  const [held, setHeld] = useState<TalkPreview | null>(null);
  const table = useTable({
    features: gameTableFeatures,
    columns: heldColumns,
    data: talks.data?.held ?? [],
    getRowId: (r) => String(r.id),
  });
  if (talks.isError)
    return <LoadError title="Conversations could not be read" error={talks.error} />;
  if (!talks.data) return <Loading />;
  return (
    <Stack>
      <Title order={2}>Conversations</Title>
      <SimpleGrid cols={{ base: 1, lg: 2 }}>
        <Stack>
          <Available talks={talks.data.available} onOpen={setOpen} />
          <DataTable
            table={table}
            label="Held"
            rowTestId="held-row"
            empty="You have not held a conversation yet."
          />
        </Stack>
        {open ? (
          <Conversation
            key={`${open.kind}-${open.subject_id}`}
            slug={slug}
            talk={open}
            onClose={() => setOpen(null)}
            onHeld={(view) => {
              setHeld(view);
              setOpen(null);
            }}
          />
        ) : (
          <Stack gap="xs">
            {held && (
              <Alert color="teal" title={held.title} data-testid="talk-outcome">
                <Text size="sm">
                  {held.counterpart} took it {REACTION_WORD[held.reaction] ?? held.reaction}.{' '}
                  <Glossed text={`${held.counts} ${held.amounts}`} prose />
                </Text>
              </Alert>
            )}
            <Text c="dimmed">Open a conversation to hold it.</Text>
          </Stack>
        )}
      </SimpleGrid>
    </Stack>
  );
}
