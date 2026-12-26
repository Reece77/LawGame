import {
  Alert,
  Button,
  Checkbox,
  List,
  NumberInput,
  SegmentedControl,
  Select,
  Stack,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { useState } from 'react';
import { useNavigate } from 'react-router';
import { useMeta, useNewGame } from '../lib/api';
import { LoadError } from '../core/components/ScreenState';
import { useChallenges } from '../lib/modesApi';

function slugify(name: string): string {
  return name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 63);
}

export function NewGameScreen() {
  const meta = useMeta();
  const create = useNewGame();
  const navigate = useNavigate();
  const [firmName, setFirmName] = useState('Founders LLP');
  const [scenario, setScenario] = useState<string | null>('biglaw_spinout');
  const [difficulty, setDifficulty] = useState<string | null>('standard');
  const [background, setBackground] = useState<string | null>(null); // null: the scenario's
  const [age, setAge] = useState<string | number>(''); // PT-M17: '' = the default age
  const [family, setFamily] = useState<string | null>('none'); // PT-M17 (TST 45.1)
  const [childAges, setChildAges] = useState('');
  // PT-M29: a campaign or a challenge, and the tutorial (which changes no result)
  const challenges = useChallenges();
  const [mode, setMode] = useState('campaign');
  const [challenge, setChallenge] = useState<string | null>(null);
  const [tutorial, setTutorial] = useState(false);
  const [seed, setSeed] = useState<string | number>(''); // PT-M30f (A-18): '' = a random one
  const slug = slugify(firmName) || 'firm';
  const playable = (challenges.data ?? []).filter(
    (c) =>
      (c.starts.length === 0 || c.starts.includes(scenario ?? '')) &&
      (!c.ironman_only || difficulty === 'ironman'),
  );
  const chosen = mode === 'challenge' ? playable.find((c) => c.id === challenge) : undefined;
  const scenarioInfo = meta.data?.scenarios.find((s) => s.id === scenario);

  const start = () =>
    create.mutate(
      {
        slug,
        firm_name: firmName,
        scenario_id: scenario ?? undefined,
        difficulty: difficulty ?? undefined,
        background: background ?? undefined,
        founder_age: age === '' ? undefined : Number(age),
        family: (family ?? 'none') as 'none' | 'partner' | 'children',
        child_ages:
          family === 'children'
            ? childAges
                .split(',')
                .map((a) => Number(a.trim()))
                .filter((a) => Number.isFinite(a) && a >= 0)
            : [],
        challenge: chosen?.id,
        seed: seed === '' ? undefined : Number(seed),
        tutorial,
      },
      { onSuccess: (game) => navigate(`/game/${game.slug}`) },
    );

  return (
    <Stack maw={480} mx="auto" mt={80} gap="md">
      <Title order={2}>New game</Title>
      {meta.isError && (
        <LoadError
          title="The game's options could not be read: the firm starts on the defaults"
          error={meta.error}
        />
      )}
      {challenges.isError && (
        <LoadError title="The challenges could not be read" error={challenges.error} />
      )}
      <TextInput
        label="Firm name"
        value={firmName}
        onChange={(e) => setFirmName(e.currentTarget.value)}
      />
      <Select
        label="Scenario"
        data={(meta.data?.scenarios ?? []).map((s) => ({ value: s.id, label: s.name }))}
        value={scenario}
        onChange={setScenario}
        description={
          scenarioInfo && `Founded ${scenarioInfo.founding_label}. ${scenarioInfo.description}`
        }
        data-testid="scenario"
      />
      <Select
        label="Difficulty"
        data={(meta.data?.difficulties ?? []).map((d) => ({ value: d.id, label: d.name }))}
        value={difficulty}
        onChange={setDifficulty}
      />
      <SegmentedControl
        data={[
          { value: 'campaign', label: 'Campaign' },
          { value: 'challenge', label: 'Challenge' },
        ]}
        value={mode}
        onChange={setMode}
        data-testid="mode"
      />
      {mode === 'challenge' && (
        <Select
          label="Challenge"
          placeholder={playable.length ? 'Choose a challenge' : 'None for this start'}
          data={playable.map((c) => ({ value: c.id, label: c.name }))}
          value={chosen?.id ?? null}
          onChange={setChallenge}
          data-testid="challenge"
        />
      )}
      {chosen && (
        <Stack gap={4} data-testid="challenge-detail">
          <Text size="sm">{chosen.description}</Text>
          <List size="sm">
            {chosen.goals.map((g) => (
              <List.Item key={g}>{g}</List.Item>
            ))}
            {chosen.keep.map((g) => (
              <List.Item key={g}>Throughout: {g}</List.Item>
            ))}
            {chosen.limits.map((l) => (
              <List.Item key={l}>Rule: {l}</List.Item>
            ))}
          </List>
          <Text size="xs" c="dimmed">
            Judged by {chosen.deadline_label}.
          </Text>
        </Stack>
      )}
      <Select
        label="Your background"
        placeholder="The scenario's founding partner"
        clearable
        data={(meta.data?.backgrounds ?? []).map((b) => ({ value: b.key, label: b.label }))}
        value={background}
        onChange={setBackground}
        description={meta.data?.backgrounds.find((b) => b.key === background)?.description}
      />
      <NumberInput
        label="Your age"
        placeholder="The scenario's default"
        min={34}
        max={52}
        value={age}
        onChange={setAge}
        data-testid="founder-age"
      />
      <Select
        label="Family"
        data={[
          { value: 'none', label: 'None' },
          { value: 'partner', label: 'A partner' },
          { value: 'children', label: 'A partner and children' },
        ]}
        value={family}
        onChange={setFamily}
      />
      {family === 'children' && (
        <TextInput
          label="Children's ages"
          placeholder="e.g. 4, 9"
          value={childAges}
          onChange={(e) => setChildAges(e.currentTarget.value)}
        />
      )}
      <NumberInput
        label="World seed"
        description="Optional: the same seed and choices give the same game. Leave it empty for a new world."
        placeholder="Random"
        min={0}
        max={Number.MAX_SAFE_INTEGER}
        allowDecimal={false}
        allowNegative={false}
        value={seed}
        onChange={setSeed}
        data-testid="seed"
      />
      <Checkbox
        label="Guide my first months (the tutorial; it changes nothing in the game)"
        checked={tutorial}
        onChange={(e) => setTutorial(e.currentTarget.checked)}
        data-testid="tutorial"
      />
      {create.error && <Alert color="warn">{create.error.message}</Alert>}
      <Button
        onClick={start}
        loading={create.isPending}
        disabled={!firmName.trim() || (mode === 'challenge' && !chosen)}
      >
        Found the firm
      </Button>
    </Stack>
  );
}
