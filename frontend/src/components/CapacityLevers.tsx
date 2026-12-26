import { Alert, Button, Group, NumberInput, Select, Stack, Text } from '@mantine/core';
import { useState } from 'react';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatBpPercent, formatMoneyWhole } from '../core/lib/format';
import { useCapacity, useCapacityAction, type Capacity } from '../lib/api';

// PT-M30e (playtest N-1): the levers for a downturn on the Org screen: lay-offs, short time and
// deferring the incoming class. The engine owns every rule and cost; this only sends the choice.
export function CapacityLevers({ slug }: { slug: string }) {
  const capacity = useCapacity(slug);
  if (capacity.isError)
    return <LoadError title="The firm's capacity could not be read" error={capacity.error} />;
  if (!capacity.data) return <Loading label="Loading the firm's capacity" />;
  return <Levers key={capacity.data.short_time_bp} slug={slug} c={capacity.data} />;
}

function Levers({ slug, c }: { slug: string; c: Capacity }) {
  const action = useCapacityAction(slug);
  const [person, setPerson] = useState<string | null>(null);
  const [pct, setPct] = useState<number | string>(c.short_time_bp / 100);
  const [months, setMonths] = useState<number | string>(c.class_max_months);
  const chosen = c.people.find((p) => String(p.person_id) === person);
  return (
    <div className="tst-panel" data-testid="capacity-levers">
      <h3 className="tst-ptitle">Capacity</h3>
      {action.error && (
        <Alert color="red" withCloseButton onClose={() => action.reset()}>
          {action.error.message}
        </Alert>
      )}
      <Stack gap="sm">
        <Text size="sm" c="dimmed">
          {c.utilisation_bp === null
            ? 'Nobody has recorded hours yet.'
            : `The firm used ${formatBpPercent(c.utilisation_bp)} of its billable hours last month.`}{' '}
          Each of these saves money when work is short, and costs morale or reputation.
        </Text>
        <Group align="end">
          <Select
            label="Let someone go"
            placeholder="Least worked first"
            searchable
            data={c.people.map((p) => ({
              value: String(p.person_id),
              label: `${p.name}, ${p.role} (${p.hours} h last month)`,
            }))}
            value={person}
            onChange={setPerson}
            data-testid="lay-off-person"
            w={360}
          />
          <Button
            size="xs"
            color="red"
            disabled={!chosen}
            loading={action.isPending}
            onClick={() => {
              if (chosen) action.mutate({ kind: 'lay_off', personId: chosen.person_id });
              setPerson(null);
            }}
            data-testid="lay-off"
          >
            {chosen ? `Let go (${formatMoneyWhole(chosen.severance_cents)} severance)` : 'Let go'}
          </Button>
        </Group>
        <Group align="end">
          <NumberInput
            label="Hours and pay below partner, % of full time"
            min={c.short_time_min_bp / 100}
            max={100}
            step={5}
            allowDecimal={false}
            value={pct}
            onChange={setPct}
            data-testid="short-time"
            w={320}
          />
          <Button
            size="xs"
            loading={action.isPending}
            onClick={() =>
              action.mutate({ kind: 'short_time', pctBp: Math.round(Number(pct) * 100) })
            }
            data-testid="short-time-save"
          >
            Set
          </Button>
        </Group>
        {c.class_size > 0 ? (
          <Group align="end">
            <NumberInput
              label={`Defer the incoming class of ${c.class_size}, months`}
              min={1}
              max={c.class_max_months}
              allowDecimal={false}
              value={months}
              onChange={setMonths}
              data-testid="defer-months"
              w={320}
            />
            <Button
              size="xs"
              loading={action.isPending}
              onClick={() => action.mutate({ kind: 'defer_class', months: Number(months) })}
              data-testid="defer-class"
            >
              Defer
            </Button>
            <Text size="sm" c="dimmed">
              {formatMoneyWhole(c.class_stipend_month_cents)} in stipends for each month
            </Text>
          </Group>
        ) : (
          <Text size="sm" c="dimmed" data-testid="no-class">
            No signed class is waiting to start, so there is none to defer.
          </Text>
        )}
      </Stack>
    </div>
  );
}
