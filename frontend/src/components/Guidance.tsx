import { Badge, Button, Card, Checkbox, Group, Stack, Text, Title } from '@mantine/core';
import { useState } from 'react';
import { Link } from 'react-router';
import { Loading, LoadError } from '../core/components/ScreenState';
import { useGuidance, useNeeds } from '../lib/api';
import { Glossed } from './Term';

// The Overview's guidance (PT-M7; TST M29's 42.2 and 42.3), and PT-M30c's Needs you now: what
// needs the managing partner, the most urgent first (before Continue, this month, waiting, worth
// a look), each linked to the screen that resolves it; and the guided first year's Getting
// started checklist. Everything is the API's; dismissing the checklist is a browser setting
// (localStorage), like a table's view.
const URGENCY_COLOR = ['red', 'warn', 'accent', 'gray'] as const;

function dismissKey(slug: string): string {
  return `ptk.gettingStarted.${slug}`;
}

function readDismissed(slug: string): boolean {
  try {
    return window.localStorage.getItem(dismissKey(slug)) === '1';
  } catch {
    return false;
  }
}

export function Guidance({ slug }: { slug: string }) {
  const guidance = useGuidance(slug);
  const needs = useNeeds(slug);
  const [dismissed, setDismissed] = useState(() => readDismissed(slug));
  const g = guidance.data;
  const dismiss = () => {
    try {
      window.localStorage.setItem(dismissKey(slug), '1');
    } catch {
      // a private window: the checklist simply stays
    }
    setDismissed(true);
  };
  return (
    <Group align="flex-start" mt="md">
      <Card withBorder maw={560} data-testid="what-next">
        <Title order={4} mb="xs">
          Needs you now
        </Title>
        {needs.isPending ? (
          <Loading label="Loading what needs you" />
        ) : needs.isError ? (
          <LoadError title="What needs you could not be loaded" error={needs.error} />
        ) : needs.data.items.length === 0 ? (
          <Text size="sm" c="dimmed">
            Nothing needs you this month.
          </Text>
        ) : (
          <Stack gap={6}>
            {needs.data.items.map((item) => (
              <Group
                key={item.key}
                gap="xs"
                wrap="nowrap"
                align="flex-start"
                data-testid="need-item"
              >
                <Badge
                  size="xs"
                  variant="light"
                  color={URGENCY_COLOR[item.urgency] ?? 'gray'}
                  miw={104}
                  data-testid="need-urgency"
                >
                  {item.urgency_label}
                </Badge>
                <Text size="sm" data-testid="what-next-item">
                  <Glossed text={item.text} prose />{' '}
                  <Link to={item.screen ? `/game/${slug}/${item.screen}` : `/game/${slug}`}>
                    Open
                  </Link>
                </Text>
              </Group>
            ))}
          </Stack>
        )}
      </Card>
      {g && g.first_year && !dismissed && (
        <Card withBorder maw={460} data-testid="getting-started">
          <Group justify="space-between" mb="xs">
            <Title order={4}>Getting started</Title>
            <Button size="xs" variant="subtle" onClick={dismiss}>
              Dismiss
            </Button>
          </Group>
          <Text size="xs" c="dimmed" mb="xs">
            The firm&apos;s first-year decisions. They are not the tutorial&apos;s steps: each ticks
            when you have made it yourself.
          </Text>
          <Stack gap={4}>
            {g.getting_started.map((step) => (
              <Checkbox
                key={step.key}
                readOnly
                checked={step.done}
                data-testid={`step-${step.key}`}
                label={step.text}
              />
            ))}
          </Stack>
        </Card>
      )}
    </Group>
  );
}
