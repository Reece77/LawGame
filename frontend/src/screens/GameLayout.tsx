import {
  Alert,
  AppShell,
  Badge,
  Button,
  Group,
  Kbd,
  Modal,
  NavLink,
  ScrollArea,
  Table,
  Text,
} from '@mantine/core';
import { useCallback, useState } from 'react';
import { Link, Outlet, useLocation, useNavigate, useParams } from 'react-router';
import { EventCard } from '../components/EventCard';
import { HolidayButton } from '../components/HolidayButton';
import { TutorialCoach } from '../components/TutorialCoach';
import { ScreenErrorBoundary } from '../core/components/ScreenErrorBoundary';
import { useAdvance, useEvent, useGame, useInbox } from '../lib/api';
import { useMode } from '../lib/modesApi';
import { SHORTCUTS, useShortcuts } from '../lib/shortcuts';

export function GameLayout() {
  const { slug = '' } = useParams();
  const game = useGame(slug);
  const advance = useAdvance(slug);
  const inbox = useInbox(slug);
  const unread = (inbox.data ?? []).filter((i) => !i.read).length;
  const ended = game.data !== undefined && game.data.game_state !== 'active';
  // PT-M6: a critical event blocks Continue until it is answered (spec 15).
  const blockingId = game.data?.blocking_event_id ?? null;
  const blocking = useEvent(slug, blockingId);
  const mode = useMode(slug); // PT-M29: a challenge's name and verdict in the header
  const challenge = mode.data?.challenge;
  const location = useLocation();
  const navigate = useNavigate();
  const [keysOpen, setKeysOpen] = useState(false); // PT-M30c: the keyboard shortcuts
  const go = useCallback(
    (screen: string) => void navigate(screen ? `/game/${slug}/${screen}` : `/game/${slug}`),
    [navigate, slug],
  );
  const help = useCallback(() => setKeysOpen(true), []);
  useShortcuts(go, help);
  // PT-M30c: why Continue is not available, as text (a disabled button's title never shows)
  const held =
    blockingId !== null
      ? 'Answer the critical decision first.'
      : ended
        ? 'The campaign is over.'
        : null;

  return (
    <AppShell header={{ height: 52 }} navbar={{ width: 200, breakpoint: 'sm' }} padding="md">
      <AppShell.Header>
        <a href="#ptk-main" className="ptk-skip">
          Skip to the screen
        </a>
        <Group h="100%" px="md" justify="space-between">
          <Group gap="xs">
            <Text fw={600}>{game.data?.firm_name ?? 'Partner Track'}</Text>
            {challenge && (
              <Badge
                variant="light"
                color={
                  mode.data?.result === 'success'
                    ? 'green'
                    : mode.data?.result === 'failure'
                      ? 'red'
                      : 'accent'
                }
                title={`${challenge.goals.join('; ')}. By ${challenge.deadline_label}.`}
                data-testid="challenge-badge"
              >
                {challenge.name}
                {mode.data?.result === 'success' && ` · met (${mode.data.score} points)`}
                {mode.data?.result === 'failure' && ' · failed'}
              </Badge>
            )}
          </Group>
          <Group>
            {held && (
              <Text size="sm" c="dimmed" data-testid="continue-held">
                {held}
              </Text>
            )}
            <Text data-testid="date">{game.data?.date_label ?? ''}</Text>
            <HolidayButton slug={slug} disabled={ended || !game.data || blockingId !== null} />
            {ended ? (
              // PT-M30f (D-1): the campaign's last button opens its ending
              <Button component={Link} to={`/game/${slug}/ending`} data-testid="see-ending">
                See how it ended
              </Button>
            ) : (
              <Button
                onClick={() =>
                  advance.mutate(undefined, {
                    onSuccess: (g) => {
                      if (g.game_state !== 'active') go('ending');
                    },
                  })
                }
                loading={advance.isPending}
                data-testid="continue"
                disabled={!game.data || blockingId !== null}
              >
                Continue
              </Button>
            )}
          </Group>
        </Group>
      </AppShell.Header>
      <AppShell.Navbar p="xs">
        {/* PT-M11: the links scroll when they outgrow the window */}
        <AppShell.Section grow component={ScrollArea}>
          <NavLink component={Link} to={`/game/${slug}`} label="Overview" />
          <NavLink
            component={Link}
            to={`/game/${slug}/inbox`}
            label={unread ? `Inbox (${unread})` : 'Inbox'}
          />
          <NavLink component={Link} to={`/game/${slug}/people`} label="People" />
          <NavLink component={Link} to={`/game/${slug}/alumni`} label="Alumni" />
          <NavLink component={Link} to={`/game/${slug}/matters`} label="Matters" />
          <NavLink component={Link} to={`/game/${slug}/trials`} label="Trials" />
          <NavLink component={Link} to={`/game/${slug}/clients`} label="Clients" />
          <NavLink component={Link} to={`/game/${slug}/practices`} label="Practices" />
          <NavLink component={Link} to={`/game/${slug}/recruitment`} label="Recruitment" />
          <NavLink component={Link} to={`/game/${slug}/org`} label="Org" />
          <NavLink component={Link} to={`/game/${slug}/automation`} label="Automation" />
          <NavLink component={Link} to={`/game/${slug}/technology`} label="Technology" />
          <NavLink component={Link} to={`/game/${slug}/finance`} label="Finance" />
          <NavLink component={Link} to={`/game/${slug}/market`} label="Market" />
          <NavLink component={Link} to={`/game/${slug}/rankings`} label="Rankings" />
          <NavLink component={Link} to={`/game/${slug}/offices`} label="Offices" />
          <NavLink component={Link} to={`/game/${slug}/risk`} label="Risk" />
          <NavLink component={Link} to={`/game/${slug}/capital`} label="Capital" />
          <NavLink component={Link} to={`/game/${slug}/mergers`} label="Mergers" />
          <NavLink component={Link} to={`/game/${slug}/conversations`} label="Conversations" />
          <NavLink component={Link} to={`/game/${slug}/press`} label="Press" />
          <NavLink component={Link} to={`/game/${slug}/partnership`} label="Partnership" />
          <NavLink component={Link} to={`/game/${slug}/history`} label="History" />
          {ended && <NavLink component={Link} to={`/game/${slug}/ending`} label="The ending" />}
          <NavLink component={Link} to={`/game/${slug}/founder`} label="Founder" />
          <NavLink component={Link} to={`/game/${slug}/family`} label="Family" />
          <NavLink component={Link} to={`/game/${slug}/glossary`} label="Glossary" />
          <NavLink
            component="button"
            label="Keyboard shortcuts"
            onClick={() => setKeysOpen(true)}
          />
          <NavLink component={Link} to="/" label="Main menu" />
        </AppShell.Section>
      </AppShell.Navbar>
      <AppShell.Main id="ptk-main" tabIndex={-1}>
        {advance.error && (
          <Alert color="red" title="The month could not be played" mb="md" role="alert">
            {advance.error.message}
          </Alert>
        )}
        {game.error && (
          <Alert color="red" title="The save could not be read" mb="md" role="alert">
            {game.error.message}
          </Alert>
        )}
        {/* PT-M30c: a screen that fails to render shows why, and the next screen starts clean */}
        <ScreenErrorBoundary key={location.pathname}>
          <Outlet />
        </ScreenErrorBoundary>
      </AppShell.Main>
      <Modal opened={keysOpen} onClose={() => setKeysOpen(false)} title="Keyboard shortcuts">
        <Text size="sm" mb="xs">
          Press <Kbd>g</Kbd> then a letter to open a screen; <Kbd>Tab</Kbd> moves through a screen,
          and the first <Kbd>Tab</Kbd> offers to skip the navigation.
        </Text>
        <Table data-testid="shortcuts">
          <Table.Tbody>
            {SHORTCUTS.map((s) => (
              <Table.Tr key={s.key}>
                <Table.Td>
                  <Kbd>g</Kbd> <Kbd>{s.key}</Kbd>
                </Table.Td>
                <Table.Td>{s.label}</Table.Td>
              </Table.Tr>
            ))}
            <Table.Tr>
              <Table.Td>
                <Kbd>?</Kbd>
              </Table.Td>
              <Table.Td>This list</Table.Td>
            </Table.Tr>
          </Table.Tbody>
        </Table>
      </Modal>
      <Modal
        opened={blockingId !== null && blocking.data !== undefined}
        onClose={() => undefined}
        withCloseButton={false}
        closeOnClickOutside={false}
        closeOnEscape={false}
        size="lg"
        title="A critical decision waits"
        data-testid="critical-modal"
      >
        {blocking.data && <EventCard slug={slug} event={blocking.data} />}
      </Modal>
      <TutorialCoach slug={slug} />
    </AppShell>
  );
}
