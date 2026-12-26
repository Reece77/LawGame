import { Badge, Button, Card, Group, Select, Stack, Text, Title } from '@mantine/core';
import { memo, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router';
import { EventCard } from '../components/EventCard';
import { Glossed } from '../components/Term';
import { Loading, LoadError } from '../core/components/ScreenState';
import { PitchCard } from '../components/PitchCard';
import {
  INBOX_PAGE,
  useEvents,
  useInbox,
  useMarkInboxRead,
  type GameEvent,
  type InboxItem,
} from '../lib/api';
import { useLeadership, type SeatPitch } from '../lib/leadership';

// The inbox (spec 16; TST's inbox): offers, the summer programme, resignations, bonuses,
// written texts (briefings, letters, memos, seat reports) and events (PT-M6), whose cards are
// answered here; seat holders' pitches (PT-M8) are answered here too.
// Newest first. PT-M30c: every item links to the screen that resolves it (the API's `screen`),
// and its terms carry their glossary help.
function linkTo(slug: string, item: InboxItem): string {
  return item.screen ? `/game/${slug}/${item.screen}` : `/game/${slug}`;
}

// PT-M30c fix: each card renders again only when its own item changes. The inbox is already
// cached when the screen opens (the navigation's unread count reads it), so every card drew
// twice, once from the cache and again when the refetch answered; React Query keeps unchanged
// items as the same objects, so the second pass now skips them (some 0.2-0.4 s with the 2034
// save's inbox).
const Event = memo(EventCard);
const NO_ITEMS: InboxItem[] = [];

const InboxCard = memo(function InboxCard(props: {
  slug: string;
  item: InboxItem;
  fresh: boolean;
}) {
  const { slug, item, fresh } = props;
  const to = linkTo(slug, item);
  return (
    <Card withBorder data-testid="inbox-item">
      <Group justify="space-between">
        <Text fw={fresh ? 600 : 400}>
          <Link to={to} data-testid="inbox-link">
            <Glossed text={item.title} prose />
          </Link>
        </Text>
        <Group gap={6}>
          {fresh && (
            <Badge size="xs" variant="filled" data-testid="inbox-new">
              New
            </Badge>
          )}
          <Text size="sm" c="dimmed">
            {item.date_label}
          </Text>
        </Group>
      </Group>
      <Text size="sm" style={{ whiteSpace: 'pre-line' }}>
        <Glossed text={item.body} prose />
      </Text>
    </Card>
  );
});

export function InboxScreen() {
  const { slug = '' } = useParams();
  const [limit, setLimit] = useState(INBOX_PAGE);
  const [topic, setTopic] = useState<string | null>(null);
  const inbox = useInbox(slug, limit);
  const events = useEvents(slug);
  const markRead = useMarkInboxRead(slug);
  const items = inbox.data ?? NO_ITEMS;
  // PT-M30f (A-22): opening the inbox reads it. What was unread stays marked New while this
  // screen is open, and is read the next time.
  const [fresh, setFresh] = useState<ReadonlySet<number>>(new Set());
  const { mutate: readAll, isPending: reading, isError: unreadable } = markRead;
  const unread = items.some((i) => !i.read);
  useEffect(() => {
    if (!unread || reading || unreadable) return;
    const ids = items.filter((i) => !i.read).map((i) => i.id);
    readAll(undefined, { onSuccess: () => setFresh((old) => new Set([...old, ...ids])) });
  }, [items, unread, reading, unreadable, readAll]);
  const topics = [...new Set(items.map((i) => i.topic ?? ''))].sort();
  const shown = topic === null ? items : items.filter((i) => i.topic === topic);
  const byId = new Map<number, GameEvent>((events.data ?? []).map((e) => [e.id, e]));
  const leadership = useLeadership(slug);
  const pitches = new Map<number, SeatPitch>(
    (leadership.data?.pitches ?? []).map((p) => [p.id, p]),
  );
  const shownPitches = new Set<number>();
  return (
    <Stack>
      <Group justify="space-between">
        <Title order={2}>Inbox</Title>
        <Select
          aria-label="Show"
          placeholder="Everything"
          data={topics}
          value={topic}
          onChange={(v) => setTopic(v === null ? null : String(v))}
          clearable
          data-testid="inbox-topic"
        />
      </Group>
      {inbox.isPending && <Loading />}
      {inbox.isError && <LoadError title="The inbox could not be loaded" error={inbox.error} />}
      {inbox.isSuccess && items.length === 0 && <Text c="dimmed">Nothing yet.</Text>}
      {markRead.error && (
        <LoadError title="The items could not be marked read" error={markRead.error} />
      )}
      {inbox.isSuccess && items.length > 0 && shown.length === 0 && (
        <Text c="dimmed">Nothing on this in the items shown.</Text>
      )}
      {shown.map((item) => {
        const event =
          item.link_kind === 'event' && item.link_id !== null ? byId.get(item.link_id) : undefined;
        if (event) return <Event key={item.id} slug={slug} event={event} />;
        const pitch =
          item.link_kind === 'pitch' && item.link_id !== null
            ? pitches.get(item.link_id)
            : undefined;
        if (pitch && item.template === 'pitch' && !shownPitches.has(pitch.id)) {
          shownPitches.add(pitch.id);
          return <PitchCard key={item.id} slug={slug} pitch={pitch} />;
        }
        return (
          <InboxCard
            key={item.id}
            slug={slug}
            item={item}
            fresh={!item.read || fresh.has(item.id)}
          />
        );
      })}
      {items.length >= limit && (
        <Button
          variant="light"
          loading={inbox.isFetching}
          onClick={() => setLimit(limit + INBOX_PAGE)}
          data-testid="inbox-older"
        >
          Show older items
        </Button>
      )}
    </Stack>
  );
}
