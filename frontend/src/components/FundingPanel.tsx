import {
  Badge,
  Button,
  Card,
  Group,
  NumberInput,
  SimpleGrid,
  Stack,
  Table,
  Text,
  Title,
} from '@mantine/core';
import { useState } from 'react';
import { formatBpPercent, formatMoneyWhole } from '../core/lib/format';
import { formatBpMultiple } from '../lib/units';
import { LoadError } from '../core/components/ScreenState';
import {
  useAnswerPortfolio,
  useCloseArm,
  useDrawAdvance,
  useFunding,
  useOpenArm,
  useOpenFacility,
  useRepayAdvance,
  useSeekPortfolio,
  type Funding,
} from '../lib/fundingApi';
import { Glossed } from '../components/Term';

// PT-M26 (ADR PT-0028): the Finance screen's funding panel: what the rules allow where the
// firm practises, funders' portfolio offers and deals, the monetisation facility and the owned
// arm, with the exposure in total. Every number arrives from the API; this panel only formats.

function ErrorText({ error }: { error: Error | null }) {
  return error ? (
    <Text c="red" size="sm">
      {error.message}
    </Text>
  ) : null;
}

function Rules({ f }: { f: Funding }) {
  return (
    <Table data-testid="funding-rules">
      <Table.Thead>
        <Table.Tr>
          <Table.Th>
            <Glossed text="Jurisdiction" />
          </Table.Th>
          <Table.Th>Single cases</Table.Th>
          <Table.Th>Portfolios</Table.Th>
          <Table.Th>
            <Glossed text="Contingency fees" />
          </Table.Th>
          <Table.Th>Share of damages</Table.Th>
        </Table.Tr>
      </Table.Thead>
      <Table.Tbody>
        {f.rules.map((r) => (
          <Table.Tr key={r.jurisdiction}>
            <Table.Td>{r.name}</Table.Td>
            <Table.Td>{r.single ? 'Allowed' : 'Not yet'}</Table.Td>
            <Table.Td>{r.portfolio ? 'Allowed' : 'Not yet'}</Table.Td>
            <Table.Td>
              {r.contingency === 'dba'
                ? r.contingency_cap_bp !== null
                  ? `DBA, capped at ${formatBpPercent(r.contingency_cap_bp)}`
                  : 'DBA'
                : r.contingency === 'cfa'
                  ? 'Conditional fee'
                  : 'Allowed'}
              {r.ate ? ' (ATE insurance)' : ''}
            </Table.Td>
            <Table.Td>{r.share_binds ? 'Enforceable' : 'Multiple only'}</Table.Td>
          </Table.Tr>
        ))}
      </Table.Tbody>
    </Table>
  );
}

function Portfolios({ slug, f }: { slug: string; f: Funding }) {
  const seek = useSeekPortfolio(slug);
  const answer = useAnswerPortfolio(slug);
  const where = f.rules.filter((r) => r.portfolio);
  return (
    <Card withBorder data-testid="portfolios">
      <Title order={4} mb="xs">
        Portfolio funding
      </Title>
      <ErrorText error={seek.error ?? answer.error} />
      <Group gap="xs" mb="xs">
        {where.map((r) => (
          <Button
            key={r.jurisdiction}
            size="xs"
            variant="light"
            loading={seek.isPending}
            onClick={() => seek.mutate(r.jurisdiction)}
          >
            Ask funders ({r.name})
          </Button>
        ))}
      </Group>
      {f.offers.map((o) => (
        <Group key={o.id} justify="space-between" data-testid="portfolio-offer">
          <Text size="sm">
            {o.funder} offers to fund {o.cases} cases: {formatBpPercent(o.funded_bp)} of WIP for{' '}
            {formatBpMultiple(o.return_bp)}
            {o.share_bp > 0 ? ` or ${formatBpPercent(o.share_bp)} of recoveries` : ''}; open until{' '}
            {o.expires}
          </Text>
          <Group gap={4}>
            <Button
              size="xs"
              loading={answer.isPending}
              onClick={() => answer.mutate({ id: o.id, accept: true })}
            >
              Sign
            </Button>
            <Button
              size="xs"
              variant="subtle"
              loading={answer.isPending}
              onClick={() => answer.mutate({ id: o.id, accept: false })}
            >
              Decline
            </Button>
          </Group>
        </Group>
      ))}
      {f.portfolios.length > 0 && (
        <Table data-testid="portfolio-deals">
          <Table.Thead>
            <Table.Tr>
              <Table.Th>
                <Glossed text="Funder" />
              </Table.Th>
              <Table.Th>Terms</Table.Th>
              <Table.Th>Window</Table.Th>
              <Table.Th ta="right">Cases</Table.Th>
              <Table.Th ta="right">Advanced</Table.Th>
              <Table.Th ta="right">Paid</Table.Th>
              <Table.Th ta="right">Outstanding</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {f.portfolios.map((p) => (
              <Table.Tr key={p.id}>
                <Table.Td>
                  {p.funder} {p.status === 'closed' && <Badge size="xs">closed</Badge>}
                  {p.renegotiated && <Badge size="xs">renegotiated</Badge>}
                </Table.Td>
                <Table.Td>
                  {formatBpPercent(p.funded_bp)} for {formatBpMultiple(p.return_bp)}
                  {p.share_bp > 0 ? ` or ${formatBpPercent(p.share_bp)}` : ''}
                </Table.Td>
                <Table.Td>
                  {p.signed} to {p.window_end}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {p.cases}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(p.advanced_cents)}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(p.paid_cents)}
                </Table.Td>
                <Table.Td className="tst-num" ta="right">
                  {formatMoneyWhole(p.outstanding_cents)}
                </Table.Td>
              </Table.Tr>
            ))}
          </Table.Tbody>
        </Table>
      )}
    </Card>
  );
}

function FacilityCard({ slug, f }: { slug: string; f: Funding }) {
  const open = useOpenFacility(slug);
  const draw = useDrawAdvance(slug);
  const repay = useRepayAdvance(slug);
  const [amount, setAmount] = useState<number>(0);
  const fac = f.facility;
  return (
    <Card withBorder data-testid="facility">
      <Title order={4} mb="xs">
        <Glossed text="Advances against receivables and WIP" />
      </Title>
      <ErrorText error={open.error ?? draw.error ?? repay.error} />
      {fac === null ? (
        <Group gap="xs">
          <Button
            size="xs"
            disabled={!f.can_open_facility}
            loading={open.isPending}
            onClick={() => open.mutate()}
          >
            Open a facility
          </Button>
          {!f.can_open_facility && (
            <Text size="xs" c="dimmed" data-testid="facility-reason">
              A facility needs fees billed in the last twelve months.
            </Text>
          )}
        </Group>
      ) : (
        <Stack gap="xs">
          <Text size="sm" data-testid="facility-terms">
            Limit {formatMoneyWhole(fac.limit_cents)}; {formatBpPercent(fac.receivables_bp)} of
            receivables, {formatBpPercent(fac.wip_bp)} of WIP; {formatBpPercent(fac.rate_bp)} a
            year; {fac.status}
          </Text>
          <Text size="sm" data-testid="facility-drawn">
            Drawn {formatMoneyWhole(fac.drawn_cents)} of a base of{' '}
            {formatMoneyWhole(fac.base_cents)}; {formatMoneyWhole(fac.available_cents)} more
            available. Pledged: {formatMoneyWhole(fac.pledged_receivables_cents)} of receivables,{' '}
            {formatMoneyWhole(fac.pledged_wip_cents)} of WIP. Interest paid{' '}
            {formatMoneyWhole(fac.interest_cents)}.
          </Text>
          <Group gap="xs">
            <NumberInput
              size="xs"
              aria-label="Amount (dollars)"
              min={0}
              value={amount}
              onChange={(v) => setAmount(typeof v === 'number' ? v : 0)}
            />
            <Button
              size="xs"
              loading={draw.isPending}
              disabled={amount <= 0}
              onClick={() => draw.mutate(Math.round(amount * 100))}
            >
              Draw
            </Button>
            <Button
              size="xs"
              variant="light"
              loading={repay.isPending}
              disabled={amount <= 0 || fac.drawn_cents <= 0}
              onClick={() => repay.mutate(Math.min(Math.round(amount * 100), fac.drawn_cents))}
            >
              Repay
            </Button>
          </Group>
        </Stack>
      )}
    </Card>
  );
}

function ArmCard({ slug, f }: { slug: string; f: Funding }) {
  const open = useOpenArm(slug);
  const close = useCloseArm(slug);
  const [commit, setCommit] = useState<number>(f.arm_min_commit_cents / 100);
  const arm = f.arm;
  return (
    <Card withBorder data-testid="funding-arm">
      <Title order={4} mb="xs">
        Funding arm
      </Title>
      <ErrorText error={open.error ?? close.error} />
      {arm !== null ? (
        <Stack gap="xs">
          <Text size="sm">
            Committed {formatMoneyWhole(arm.commitment_cents)}; invested{' '}
            {formatMoneyWhole(arm.invested_cents)} in {arm.open_tranches} open tranches;{' '}
            {arm.resolved_tranches} resolved; {arm.declined} declined as adverse to a client.
          </Text>
          <Button
            size="xs"
            variant="light"
            loading={close.isPending}
            onClick={() => close.mutate()}
          >
            Stop new investments
          </Button>
        </Stack>
      ) : f.arm_entity_id === null ? (
        <Text size="sm" c="dimmed">
          <Glossed prose text="An arm needs an active ABS or company in a bar that allows one." />
        </Text>
      ) : (
        <Group gap="xs">
          <NumberInput
            size="xs"
            aria-label="Commitment (dollars)"
            min={f.arm_min_commit_cents / 100}
            value={commit}
            onChange={(v) => setCommit(typeof v === 'number' ? v : 0)}
          />
          <Button
            size="xs"
            loading={open.isPending}
            onClick={() => open.mutate(Math.round(commit * 100))}
          >
            Open the arm
          </Button>
        </Group>
      )}
    </Card>
  );
}

export function FundingPanel({ slug }: { slug: string }) {
  const funding = useFunding(slug);
  if (funding.isError)
    return <LoadError title="Litigation funding could not be read" error={funding.error} />;
  if (!funding.data) return null;
  const f = funding.data;
  return (
    <Card withBorder data-testid="funding-panel">
      <Group justify="space-between" mb="xs">
        <Title order={3}>
          <Glossed text="Litigation funding" />
        </Title>
        <Text size="sm" data-testid="funding-exposure">
          Exposure {formatMoneyWhole(f.exposure_cents)}
        </Text>
      </Group>
      <Stack>
        <Rules f={f} />
        <Portfolios slug={slug} f={f} />
        <SimpleGrid cols={{ base: 1, md: 2 }}>
          <FacilityCard slug={slug} f={f} />
          <ArmCard slug={slug} f={f} />
        </SimpleGrid>
      </Stack>
    </Card>
  );
}
