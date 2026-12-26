import { Alert, Button, Group, NumberInput, Stack, Switch, Text } from '@mantine/core';
import { useState } from 'react';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatBpPercent, formatWhole } from '../core/lib/format';
import { useFirmPolicies, usePolicyAction, type FirmPolicies as Policies } from '../lib/api';
import { Glossed } from '../components/Term';

// PT-M7a: the firm's policies on the Org screen: the pro bono credit (spec 7.8) and each
// January's rate rise; PT-M7b: the hours policy (a firm-wide billable target the default
// staffing rule plans toward). The engine owns every rule and number; this only sends the choice.
export function FirmPolicies({ slug }: { slug: string }) {
  const policies = useFirmPolicies(slug);
  const p = policies.data;
  if (policies.isError)
    return <LoadError title="The firm's policies could not be read" error={policies.error} />;
  if (!p) return <Loading label="Loading the firm's policies" />;
  // the form restarts from the engine's values whenever they change
  const key = `${p.pro_bono_credit_hours}/${p.rate_rise_bp ?? 'market'}/${p.billable_target_hours ?? 'levels'}`;
  return <PolicyForm key={key} slug={slug} p={p} />;
}

function PolicyForm({ slug, p }: { slug: string; p: Policies }) {
  const action = usePolicyAction(slug);
  const [credit, setCredit] = useState<number | string>(p.pro_bono_credit_hours);
  const [rise, setRise] = useState<number | string>((p.rate_rise_bp ?? p.market_rise_bp) / 100);
  const [market, setMarket] = useState(p.rate_rise_bp === null);
  const [levels, setLevels] = useState(
    p.billable_target_hours === null || p.billable_target_hours === undefined,
  );
  const [target, setTarget] = useState<number | string>(
    p.billable_target_hours ?? p.associate_target_hours,
  );
  return (
    <div className="tst-panel" data-testid="firm-policies">
      <h3 className="tst-ptitle">Firm policies</h3>
      {action.error && (
        <Alert color="red" withCloseButton onClose={() => action.reset()}>
          {action.error.message}
        </Alert>
      )}
      <Stack gap="sm">
        <Group align="end">
          <NumberInput
            label={<Glossed text="Pro bono hours credited a year" />}
            min={0}
            max={p.pro_bono_credit_max_hours}
            value={credit}
            onChange={setCredit}
            data-testid="pro-bono-credit"
            w={220}
          />
          <Button
            size="xs"
            loading={action.isPending}
            onClick={() => action.mutate({ kind: 'pro_bono', hours: Number(credit) })}
            data-testid="pro-bono-save"
          >
            Set
          </Button>
        </Group>
        <Text size="sm" c="dimmed" data-testid="pro-bono-current">
          Credit {formatWhole(p.pro_bono_credit_hours)} h a year; the firm does about{' '}
          {formatWhole(p.pro_bono_hours_per_lawyer)} h a lawyer a year.
        </Text>
        <Group align="end">
          <Switch
            label="Follow the market's rise"
            checked={market}
            onChange={(e) => setMarket(e.currentTarget.checked)}
            data-testid="rate-market"
          />
          <NumberInput
            label="January rate rise, %"
            min={p.rate_rise_min_bp / 100}
            max={p.rate_rise_max_bp / 100}
            step={0.5}
            decimalScale={1}
            disabled={market}
            value={rise}
            onChange={setRise}
            data-testid="rate-rise"
            w={180}
          />
          <Button
            size="xs"
            loading={action.isPending}
            onClick={() =>
              action.mutate({
                kind: 'rates',
                riseBp: market ? null : Math.round(Number(rise) * 100),
              })
            }
            data-testid="rate-save"
          >
            Set
          </Button>
        </Group>
        <Text size="sm" c="dimmed" data-testid="rate-current">
          {p.rate_rise_bp === null
            ? `Following the market: this January's rise was ${formatBpPercent(p.market_rise_bp)}; next January's is the market's then.`
            : `${formatBpPercent(p.rate_rise_bp)} each January (the market's last rise ${formatBpPercent(p.market_rise_bp)}).`}{' '}
          Card {formatBpPercent(p.rate_index_bp)} of 2005's; market{' '}
          {formatBpPercent(p.market_index_bp)}.
        </Text>
        <Group align="end">
          <Switch
            label={<Glossed text="Each level's own billable target" prose />}
            checked={levels}
            onChange={(e) => setLevels(e.currentTarget.checked)}
            data-testid="hours-levels"
          />
          <NumberInput
            label={<Glossed text="Billable target, hours a year" />}
            min={p.billable_target_min_hours}
            max={p.billable_target_max_hours}
            step={50}
            disabled={levels}
            value={target}
            onChange={setTarget}
            data-testid="hours-target"
            w={220}
          />
          <Button
            size="xs"
            loading={action.isPending}
            onClick={() =>
              action.mutate({ kind: 'hours', hours: levels ? null : Math.round(Number(target)) })
            }
            data-testid="hours-save"
          >
            Set
          </Button>
        </Group>
        <Text size="sm" c="dimmed" data-testid="hours-current">
          {p.billable_target_hours === null || p.billable_target_hours === undefined
            ? `Each level's target (an associate ${formatWhole(p.associate_target_hours)} h a year).`
            : `${formatWhole(p.billable_target_hours)} h a year for everyone: staffing plans toward it, and above capacity strain follows.`}
        </Text>
      </Stack>
    </div>
  );
}
