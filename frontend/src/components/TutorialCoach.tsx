import { Badge, Button, Group, Paper, Progress, Stack, Text } from '@mantine/core';
import { Link } from 'react-router';
import { useSetTutorial, useSkipTutorial, useTutorial } from '../lib/modesApi';

// PT-M29 sub-task 5: the tutorial's coach, beside every screen while the tutorial runs. It points
// to the screen and the control that makes the step's decision; the API ticks each step from
// what the player can see, and the tutorial changes no rule and no result. Skip at any step.
export function TutorialCoach({ slug }: { slug: string }) {
  const q = useTutorial(slug);
  const turnOff = useSetTutorial(slug);
  const skip = useSkipTutorial(slug);
  const t = q.data;
  if (!t || !t.on || t.skipped) return null;
  const done = t.steps.filter((s) => s.done).length;
  const step = t.steps.find((s) => s.key === t.current);
  return (
    <Paper
      withBorder
      shadow="md"
      p="sm"
      w={320}
      style={{ position: 'fixed', right: 16, bottom: 16, zIndex: 150 }}
      data-testid="tutorial-coach"
    >
      <Stack gap={6}>
        <Group justify="space-between">
          <Text fw={600} size="sm">
            Tutorial
          </Text>
          <Badge size="xs" variant="light" data-testid="tutorial-progress">
            {done} of {t.steps.length}
          </Badge>
        </Group>
        <Progress value={(100 * done) / Math.max(t.steps.length, 1)} size="xs" />
        {t.finished ? (
          <>
            <Text size="sm" data-testid="tutorial-finished">
              Every step is done: the firm's first year is played.
            </Text>
            <Button size="xs" variant="light" onClick={() => turnOff.mutate(false)}>
              Close the tutorial
            </Button>
          </>
        ) : step ? (
          <>
            <Text size="sm" fw={600} data-testid="tutorial-step">
              {step.title}
            </Text>
            <Text size="xs" c="dimmed">
              {step.months_label} · use <b>{step.control}</b>
            </Text>
            <Text size="sm">{step.text}</Text>
            <Group gap="xs">
              <Button
                size="xs"
                component={Link}
                to={step.screen ? `/game/${slug}/${step.screen}` : `/game/${slug}`}
                data-testid="tutorial-go"
              >
                Show me
              </Button>
              <Button
                size="xs"
                variant="subtle"
                onClick={() => skip.mutate()}
                data-testid="tutorial-skip"
              >
                Skip the tutorial
              </Button>
            </Group>
          </>
        ) : (
          <Text size="sm" c="dimmed" data-testid="tutorial-waiting">
            Nothing to do yet: play on and the next step will appear (month {t.month}).
          </Text>
        )}
        <Group gap={4}>
          {t.steps.map((s) => (
            <Badge
              key={s.key}
              size="xs"
              variant={s.done ? 'filled' : 'outline'}
              color={s.done ? 'accent' : 'gray'}
              title={s.title}
            >
              {s.title}
            </Badge>
          ))}
        </Group>
      </Stack>
    </Paper>
  );
}
