import {
  Alert,
  Badge,
  Button,
  Group,
  NumberInput,
  Progress,
  Select,
  SimpleGrid,
  Stack,
  Table,
  Text,
  Title,
} from '@mantine/core';
import { useState, type DragEvent } from 'react';
import { Link, useParams } from 'react-router';
import { AttributeRange } from '../core/components/AttributeRange';
import { EnergyCost } from '../components/EnergyCost';
import { Explain } from '../components/Explain';
import { StrainBar } from '../components/StrainBar';
import { OutsourcePanel } from '../components/Competitors';
import {
  useMatter,
  useMatterAction,
  useMatterMoney,
  useMatterMoneyById,
  useRecentBills,
  useWriteDown,
  usePracticeLabels,
  useStaffingBoard,
  type BoardPerson,
  type CaseView,
  type MatterAction,
  type MatterDetail,
  type StaffingBoard,
} from '../lib/api';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatBpShort, formatHours, formatMoneyWhole, humanize } from '../core/lib/format';
import { formatBpMultiple, formatPct, formatPctRange } from '../lib/units';
import { Glossed } from '../components/Term';

// A matter (spec 16): the staffing board (drag people onto the matter, hours a month, strain
// warnings), phase timeline, bills, events and settlement offers. The engine decides every
// rule: an over-capacity assignment or a conflict comes back as its error, shown as sent.

const DRAG_TYPE = 'application/x-ptk-person';
const DEFAULT_HOURS = 20;

function Stat({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <Text size="xs" c="dimmed">
        <Glossed text={label} />
      </Text>
      <div className="tst-num">{children}</div>
    </div>
  );
}

export function MatterScreen() {
  const { slug = '', matterId = '0' } = useParams();
  const id = Number(matterId);
  const matter = useMatter(slug, id);
  const board = useStaffingBoard(slug, id);
  const action = useMatterAction(slug, id);
  if (matter.isError)
    return <LoadError title="The matter could not be read" error={matter.error} />;
  if (!matter.data) return <Loading />;
  const m = matter.data;
  const run = (a: MatterAction) => action.mutate(a);
  return (
    <Stack gap="lg">
      <div>
        <Group gap="xs">
          <Title order={2} data-testid="matter-name">
            <Glossed text={m.name} />
          </Title>
          <Badge variant="light" data-testid="matter-status">
            {humanize(m.outcome ?? m.status)}
          </Badge>
          {m.critical && (
            <Badge color="orange" variant="light">
              Critical
            </Badge>
          )}
          {m.pro_bono && (
            <Badge color="teal" variant="light" data-testid="pro-bono-badge">
              <Glossed text="Pro bono" />
            </Badge>
          )}
        </Group>
        <Text c="dimmed" size="sm">
          <Link to={`/game/${slug}/clients/${m.client.id}`}>{m.client.name}</Link> · {m.kind_label}
          {m.adverse && ` · against ${m.adverse}`}
          {m.office_id !== 0 && m.office && (
            <span data-testid="matter-office">{` · ${m.office} office`}</span>
          )}
          {m.law && <span data-testid="matter-law">{` · under ${m.law} law`}</span>}
          {m.court && ` · ${m.court}`}
          {m.judge && ` · ${m.judge}`}
          {m.opposing_counsel && (
            <span data-testid="opposing-counsel">
              {' · opposing counsel '}
              {m.opposing_firm_id ? (
                <Link to={`/game/${slug}/market/rivals/${m.opposing_firm_id}`}>
                  {m.opposing_counsel}
                </Link>
              ) : (
                m.opposing_counsel
              )}
            </span>
          )}
        </Text>
      </div>

      {action.error && (
        <Alert
          color="red"
          title="That can't be done"
          withCloseButton
          onClose={() => action.reset()}
          data-testid="matter-error"
        >
          {action.error.message}
        </Alert>
      )}

      <MatterStats m={m} slug={slug} />
      {m.billing_model === 'contingency' && (
        <ContingencyPanel m={m} run={run} busy={action.isPending} />
      )}
      {m.status === 'conflicted' && <ConflictPanel m={m} run={run} busy={action.isPending} />}
      {m.settlement && (
        <Alert color="blue" title="Settlement offer" data-testid="settlement">
          <Group justify="space-between">
            <Text>
              The other side offers{' '}
              <span className="tst-num">{formatMoneyWhole(m.settlement.offer_cents)}</span>, open
              until {m.settlement.expires_label}.
            </Text>
            <Group>
              <Button size="xs" onClick={() => run({ kind: 'settlement', accept: true })}>
                Accept
              </Button>
              <Button
                size="xs"
                variant="default"
                onClick={() => run({ kind: 'settlement', accept: false })}
              >
                Reject
              </Button>
            </Group>
          </Group>
        </Alert>
      )}
      {m.case && <CasePanel slug={slug} m={m} c={m.case} run={run} busy={action.isPending} />}
      {m.forums.length > 0 && <ForumPanel m={m} run={run} />}
      {(m.can_assess || m.assessed_merits) && (
        <Alert color="gray" title="Early case assessment" data-testid="assessment">
          <Group justify="space-between">
            <Text size="sm">
              {m.assessed_merits
                ? `Merits as assessed: ${m.assessed_merits}.`
                : 'The lead can assess the merits this month (energy and some of their hours).'}
            </Text>
            {m.can_assess && (
              <Button
                size="xs"
                loading={action.isPending}
                onClick={() => run({ kind: 'assess' })}
                data-testid="assess-case"
              >
                Assess the case
                <EnergyCost action="case_assessment" />
              </Button>
            )}
          </Group>
        </Alert>
      )}
      <Text size="sm" c="dimmed" data-testid="matter-ai">
        {/* PT-M14 (spec 13): AI on this matter, all the API's numbers */}
        AI: this phase takes <span className="tst-num">{formatPct(m.ai_hours_pct ?? 0)}</span> of
        its base hours · <span className="tst-num">{formatPct(m.ai_exposed_pct ?? 0)}</span> of the
        work is AI-exposed · clients cut{' '}
        <span className="tst-num">{formatBpShort(m.ai_client_cut_bp ?? 0)}</span> of hourly bills
        {m.ai_product && ' · priced by a fixed-fee product'}
      </Text>
      {m.status === 'open' && <OutsourcePanel slug={slug} matterId={m.id} />}
      <PhaseTimeline m={m} />
      {board.data && (
        <StaffingBoardPanel
          m={m}
          board={board.data}
          run={run}
          busy={action.isPending}
          slug={slug}
        />
      )}
      <BillsPanel m={m} slug={slug} />
      <div className="tst-panel">
        <h3 className="tst-ptitle">Events</h3>
        {board.isError ? (
          <LoadError title="The matter's events could not be read" error={board.error} />
        ) : !board.data ? (
          <Loading label="Loading the matter's events" />
        ) : board.data.events.length === 0 ? (
          <Text size="sm" c="dimmed">
            Nothing has happened on this matter yet.
          </Text>
        ) : (
          <Stack gap={6} data-testid="matter-events">
            {board.data?.events.map((e) => (
              <div key={e.id}>
                <Text size="sm" fw={600}>
                  {e.date_label}: <Glossed text={e.title} prose />
                </Text>
                <Text size="sm" c="dimmed">
                  <Glossed text={e.body} prose />
                </Text>
              </div>
            ))}
          </Stack>
        )}
      </div>
    </Stack>
  );
}

function MatterStats({ m, slug }: { m: MatterDetail; slug: string }) {
  const practice = usePracticeLabels(slug);
  return (
    <div className="tst-panel">
      <SimpleGrid cols={{ base: 2, sm: 4, lg: 6 }} spacing="md">
        <Stat label="Practice">{practice(m.practice)}</Stat>
        <Stat label="Lead">{m.lead?.name ?? '—'}</Stat>
        <Stat label="Phase">{m.phase ? humanize(m.phase) : '—'}</Stat>
        <Stat label="Progress">{formatPct(m.progress_pct)}</Stat>
        <Stat label="Hours / budget">
          {formatHours(m.worked_hours)} / {formatHours(m.budget_hours)}
        </Stat>
        <Stat label="Hours last month">{formatHours(m.hours_last_month)}</Stat>
        <Stat label="Work done">{formatMoneyWhole(m.wip_cents)}</Stat>
        <Stat label="Expected fees">{formatMoneyWhole(m.expected_fees_cents)}</Stat>
        <Stat label="Opened / due">
          {m.opened_label} / {m.due_label}
          {m.overdue && (
            <Badge ml={6} size="xs" color="red">
              overdue
            </Badge>
          )}
        </Stat>
        <Stat label="Margin">
          <Explain metric="matter_margin" entity={m.id} label="matter margin" />
        </Stat>
        <Stat label="Realisation">
          <RealisationValue slug={slug} matterId={m.id} />
          <Explain metric="realisation" entity={m.id} label="realisation" />
        </Stat>
        <Stat label="Outlook">
          <Explain metric="outlook" entity={m.id} label="the outlook" />
        </Stat>
      </SimpleGrid>
      {m.risk_notes.length > 0 && (
        <Text size="sm" c="orange" mt="sm" data-testid="risk-notes">
          Risk {m.risk}: {m.risk_notes.join('; ')}
        </Text>
      )}
    </div>
  );
}

function ConflictPanel({
  m,
  run,
  busy,
}: {
  m: MatterDetail;
  run: (a: MatterAction) => void;
  busy: boolean;
}) {
  return (
    <Alert color="orange" title="Conflict of interest" data-testid="conflict">
      <Text size="sm" mb="xs">
        This instruction is adverse to {m.adverse || 'a current client'}. It cannot open without a
        waiver.
      </Text>
      <Group>
        <Button size="xs" loading={busy} onClick={() => run({ kind: 'waiver', advance: false })}>
          Seek a waiver
        </Button>
        <Button
          size="xs"
          variant="default"
          loading={busy}
          onClick={() => run({ kind: 'waiver', advance: true })}
        >
          Seek an advance waiver
        </Button>
      </Group>
    </Alert>
  );
}

function ForumPanel({ m, run }: { m: MatterDetail; run: (a: MatterAction) => void }) {
  const [court, setCourt] = useState<string | null>(null);
  return (
    <div className="tst-panel">
      <h3 className="tst-ptitle">Forum</h3>
      <Group>
        <Select
          aria-label="Forum"
          placeholder="Choose a court"
          data={m.forums}
          value={court}
          onChange={setCourt}
        />
        <Button disabled={!court} onClick={() => court && run({ kind: 'forum', court })}>
          File here
        </Button>
      </Group>
    </div>
  );
}

function PhaseTimeline({ m }: { m: MatterDetail }) {
  const color = { done: 'teal', current: 'accent', next: 'dark.4' } as const;
  return (
    <div className="tst-panel" data-testid="phases">
      <h3 className="tst-ptitle">Phases</h3>
      <Progress.Root size={22}>
        {m.phases.map((p) => (
          <Progress.Section key={p.key} value={p.share_pct} color={color[p.state]}>
            <Progress.Label>{humanize(p.key)}</Progress.Label>
          </Progress.Section>
        ))}
      </Progress.Root>
    </div>
  );
}

function PersonCard({
  p,
  slug,
  children,
  draggable,
}: {
  p: BoardPerson;
  slug: string;
  children?: React.ReactNode;
  draggable: boolean;
}) {
  const practice = usePracticeLabels(slug);
  const onDragStart = (e: DragEvent<HTMLDivElement>) => {
    e.dataTransfer.setData(DRAG_TYPE, String(p.person.id));
    e.dataTransfer.effectAllowed = 'copy';
  };
  return (
    <div
      className="tst-panel"
      style={{ padding: '8px 10px', cursor: draggable ? 'grab' : undefined }}
      draggable={draggable}
      onDragStart={draggable ? onDragStart : undefined}
      data-testid={p.on_team ? 'team-member' : 'board-person'}
      data-person={p.person.name}
    >
      <Group justify="space-between" wrap="nowrap">
        <div>
          <Link to={`/game/${slug}/people/${p.person.id}`}>{p.person.name}</Link>
          <Text size="xs" c="dimmed">
            <Glossed text={humanize(p.level)} prose /> · {practice(p.home_practice)} ·{' '}
            <Glossed text="familiarity" prose />{' '}
            <AttributeRange range={p.familiarity} label="Familiarity" />
          </Text>
          <Text size="xs" c="dimmed" className="tst-num">
            {formatHours(p.free_hours)} free · {formatHours(p.planned_hours)} planned ·{' '}
            {formatHours(p.hours_last_month)} last month
          </Text>
        </div>
        <StrainBar strain={p.strain} burntOut={p.burnt_out} compact />
      </Group>
      {p.warnings.map((w) => (
        <Text key={w} size="xs" c="orange" data-testid="strain-warning">
          {w}
        </Text>
      ))}
      {children}
    </div>
  );
}

function TeamControls({
  p,
  run,
  busy,
  isLead,
}: {
  p: BoardPerson;
  run: (a: MatterAction) => void;
  busy: boolean;
  isLead: boolean;
}) {
  const [hours, setHours] = useState<string | number>(p.planned_here);
  const partner = p.level === 'equity_partner' || p.level === 'income_partner';
  return (
    <Group gap="xs" mt={6}>
      <NumberInput
        size="xs"
        w={90}
        min={1}
        max={400}
        value={hours}
        onChange={setHours}
        aria-label={`Hours a month for ${p.person.name}`}
        suffix=" h"
      />
      <Button
        size="xs"
        variant="default"
        loading={busy}
        onClick={() => run({ kind: 'hours', personId: p.person.id, hours: Number(hours) })}
      >
        Set
      </Button>
      {isLead ? (
        <Badge variant="light">Lead</Badge>
      ) : (
        partner && (
          <Button
            size="xs"
            variant="subtle"
            onClick={() => run({ kind: 'lead', personId: p.person.id })}
          >
            Make lead
          </Button>
        )
      )}
      <Button
        size="xs"
        variant="subtle"
        color="red"
        onClick={() => run({ kind: 'remove', personId: p.person.id })}
        aria-label={`Remove ${p.person.name}`}
      >
        Remove
      </Button>
    </Group>
  );
}

function StaffingBoardPanel({
  m,
  board,
  run,
  busy,
  slug,
}: {
  m: MatterDetail;
  board: StaffingBoard;
  run: (a: MatterAction) => void;
  busy: boolean;
  slug: string;
}) {
  const [hours, setHours] = useState<string | number>(DEFAULT_HOURS);
  const [over, setOver] = useState(false);
  const open = m.status === 'open';
  const team = board.people.filter((p) => p.on_team);
  const others = board.people.filter((p) => !p.on_team);
  const assign = (personId: number) => run({ kind: 'assign', personId, hours: Number(hours) });
  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setOver(false);
    const id = Number(e.dataTransfer.getData(DRAG_TYPE));
    if (id) assign(id);
  };
  return (
    <div className="tst-panel" data-testid="staffing-board">
      <Group justify="space-between" mb="sm">
        <h3 className="tst-ptitle" style={{ margin: 0 }}>
          Staffing board · {board.practice_label}
        </h3>
        {open && (
          <Group gap="xs">
            <NumberInput
              size="xs"
              w={110}
              min={1}
              max={400}
              value={hours}
              onChange={setHours}
              label="Hours a month"
              suffix=" h"
            />
            <Button
              size="xs"
              variant="default"
              mt={18}
              loading={busy}
              onClick={() => run({ kind: 'default' })}
            >
              Default staffing
            </Button>
          </Group>
        )}
      </Group>
      <SimpleGrid cols={{ base: 1, md: 2 }}>
        <div
          onDragOver={(e) => {
            if (!open) return;
            e.preventDefault();
            setOver(true);
          }}
          onDragLeave={() => setOver(false)}
          onDrop={open ? onDrop : undefined}
          data-testid="team-drop"
          style={{
            minHeight: 120,
            borderRadius: 10,
            padding: 8,
            border: `1px dashed var(${over ? '--ptk-accent' : '--ptk-border'})`,
          }}
        >
          <Text size="sm" fw={600} mb={6}>
            Team {open && <span className="tst-muted">(drop people here)</span>}
          </Text>
          <Stack gap={6}>
            {team.length === 0 && (
              <Text size="sm" c="dimmed">
                Nobody is staffed.
              </Text>
            )}
            {team.map((p) => (
              <PersonCard key={p.person.id} p={p} slug={slug} draggable={false}>
                {open && (
                  <TeamControls
                    key={p.planned_here}
                    p={p}
                    run={run}
                    busy={busy}
                    isLead={m.lead?.id === p.person.id}
                  />
                )}
              </PersonCard>
            ))}
          </Stack>
        </div>
        <div>
          <Text size="sm" fw={600} mb={6}>
            Available
          </Text>
          <Stack gap={6} mah={560} style={{ overflowY: 'auto' }}>
            {others.map((p) => (
              <PersonCard key={p.person.id} p={p} slug={slug} draggable={open}>
                {open && (
                  <Button
                    size="compact-xs"
                    variant="light"
                    mt={4}
                    onClick={() => assign(p.person.id)}
                    aria-label={`Add ${p.person.name}`}
                  >
                    Add
                  </Button>
                )}
              </PersonCard>
            ))}
          </Stack>
        </div>
      </SimpleGrid>
    </div>
  );
}

function RealisationValue({ slug, matterId }: { slug: string; matterId: number }) {
  const bp = useMatterMoneyById(slug).get(matterId)?.realisation_bp;
  return (
    <span data-testid="matter-realisation">
      {bp === null || bp === undefined ? '—' : formatBpShort(bp)}
    </span>
  );
}

function BillsPanel({ m, slug }: { m: MatterDetail; slug: string }) {
  const money = useMatterMoneyById(slug).get(m.id);
  const moneyQuery = useMatterMoney(slug); // the same cached request: is it in yet?
  const bills = (useRecentBills(slug).data ?? []).filter((b) => b.matter_id === m.id);
  const writeDown = useWriteDown(slug);
  const [pct, setPct] = useState<string | number>(0);
  return (
    <div className="tst-panel" data-testid="bills">
      <h3 className="tst-ptitle">Bills</h3>
      {moneyQuery.isError ? (
        <LoadError title="The matter's billing could not be read" error={moneyQuery.error} />
      ) : !moneyQuery.data ? (
        <Loading label="Loading the matter's billing" />
      ) : !money ? (
        <Text size="sm" c="dimmed">
          No billing terms yet: work in progress stands at {formatMoneyWhole(m.wip_cents)} at
          standard rates.
        </Text>
      ) : (
        <Stack gap="sm">
          <SimpleGrid cols={{ base: 2, sm: 3, lg: 6 }}>
            <Stat label="Billing model">{humanize(money.model)}</Stat>
            <Stat label="Unbilled WIP">{formatMoneyWhole(money.wip_cents)}</Stat>
            <Stat label="Billed">
              <span data-testid="matter-billed">{formatMoneyWhole(money.billed_cents)}</span>
            </Stat>
            <Stat label="Collected">{formatMoneyWhole(money.collected_cents)}</Stat>
            <Stat label="On account">{formatMoneyWhole(money.funds_cents)}</Stat>
            <Stat label="Write-down for the next bill">{formatBpShort(money.writedown_bp)}</Stat>
          </SimpleGrid>
          {m.status === 'open' && (
            <Group gap="xs" align="end">
              <NumberInput
                size="xs"
                w={120}
                min={0}
                max={50}
                value={pct}
                onChange={setPct}
                label="Write the next bill down"
                suffix="%"
              />
              <Button
                size="xs"
                variant="default"
                loading={writeDown.isPending}
                onClick={() =>
                  writeDown.mutate({ matterId: m.id, bp: Math.round(Number(pct) * 100) })
                }
              >
                Set write-down
              </Button>
              {writeDown.error && (
                <Text size="xs" c="red">
                  {writeDown.error.message}
                </Text>
              )}
            </Group>
          )}
          {bills.length === 0 ? (
            <Text size="sm" c="dimmed">
              No open or recent bills.
            </Text>
          ) : (
            <table className="tst-table" aria-label="Matter bills">
              <thead>
                <tr>
                  <th>Issued</th>
                  <th>Billed</th>
                  <th>Outstanding</th>
                  <th>Age</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {bills.map((b) => (
                  <tr key={b.id} data-testid="matter-bill">
                    <td>{b.issued_label}</td>
                    <td className="tst-num">{formatMoneyWhole(b.billed_cents)}</td>
                    <td className="tst-num">{formatMoneyWhole(b.outstanding_cents)}</td>
                    <td className="tst-num">{b.age_days} days</td>
                    <td>
                      {humanize(b.status)}
                      {b.dispute && ' (disputed)'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Stack>
      )}
    </div>
  );
}

// PT-M12 (spec 7.7; ADR PT-0018): a contingency case's terms (no fee until a recovery) and its
// litigation funding: the terms taken, or the funder's standing offer and a button to take it.
function ContingencyPanel({
  m,
  run,
  busy,
}: {
  m: MatterDetail;
  run: (a: MatterAction) => void;
  busy: boolean;
}) {
  const share = m.contingency_share_bp ?? 0;
  return (
    <Alert color="grape" title="Contingency" data-testid="contingency">
      <Stack gap={4}>
        <Text size="sm">
          The firm takes <span className="tst-num">{formatBpShort(share)}</span> of any recovery;
          its <span className="tst-num">{formatMoneyWhole(m.contingency_wip_cents ?? 0)}</span> of
          work so far bills nothing until then.
        </Text>
        {m.funded ? (
          <Text size="sm" data-testid="funding-terms">
            Funded: the funder carries{' '}
            <span className="tst-num">{formatBpShort(m.funded_bp ?? 0)}</span> of the work (
            <span className="tst-num">{formatMoneyWhole(m.funder_advances_cents ?? 0)}</span>{' '}
            advanced, non-recourse) and is paid first from the fee, up to{' '}
            <span className="tst-num">{formatBpMultiple(m.funder_return_bp ?? 0)}</span> its
            advances.
          </Text>
        ) : m.funding_offer_bp ? (
          <Group justify="space-between">
            <Text size="sm" data-testid="funding-offer">
              A litigation funder offers to carry{' '}
              <span className="tst-num">{formatBpShort(m.funding_offer_bp)}</span> of the work for{' '}
              <span className="tst-num">{formatBpMultiple(m.funding_offer_return_bp ?? 0)}</span>{' '}
              its advances, paid first from the fee; a loss costs the firm only the rest.
            </Text>
            <Button
              size="xs"
              loading={busy}
              onClick={() => run({ kind: 'funding' })}
              data-testid="accept-funding"
            >
              Take the funding
            </Button>
          </Group>
        ) : (
          <Text size="sm" c="dimmed">
            No funder offers on this case (funding arrives from 2010).
          </Text>
        )}
      </Stack>
    </Alert>
  );
}

// PT-M30a (ADR PT-0032): the Case view. The firm's range as a chance at trial (revealed only),
// every offer and counter-offer in money, an outside expert and the trial. The API's numbers.
function CasePanel({
  slug,
  m,
  c,
  run,
  busy,
}: {
  slug: string;
  m: MatterDetail;
  c: CaseView;
  run: (a: MatterAction) => void;
  busy: boolean;
}) {
  const [counter, setCounter] = useState<number | string>('');
  const dollars = typeof counter === 'number' ? counter : Number(counter);
  return (
    <div className="tst-panel" data-testid="case-view">
      <Group justify="space-between">
        <Title order={4}>Case</Title>
        {c.trial && (
          <Link to={`/game/${slug}/trials/${m.id}`} data-testid="case-trial-link">
            {c.trial === 'listed' ? 'The trial' : `The trial (${humanize(c.trial)})`}
          </Link>
        )}
      </Group>
      <Text size="sm" data-testid="case-range">
        For the {c.side} · {humanize(c.stage)} ·{' '}
        {c.chance_lo_pct !== null && c.chance_hi_pct !== null ? (
          <>
            the firm puts its chance at trial at{' '}
            <span className="tst-num">{formatPctRange(c.chance_lo_pct, c.chance_hi_pct)}</span>
          </>
        ) : (
          'the merits are not yet known: discovery, an assessment or an expert will tell'
        )}
      </Text>
      {c.offers.length > 0 && (
        <Table mt="xs" data-testid="case-offers">
          <Table.Thead>
            <Table.Tr>
              <Table.Th>Month</Table.Th>
              <Table.Th>
                <Glossed text="Stage" />
              </Table.Th>
              <Table.Th>By</Table.Th>
              <Table.Th>Amount</Table.Th>
              <Table.Th>Result</Table.Th>
            </Table.Tr>
          </Table.Thead>
          <Table.Tbody>
            {c.offers.map((o, i) => (
              <Table.Tr key={i} data-testid="case-offer">
                <Table.Td>{o.month_label}</Table.Td>
                <Table.Td>{humanize(o.stage)}</Table.Td>
                <Table.Td>{o.by === 'firm' ? 'Us' : 'The other side'}</Table.Td>
                <Table.Td className="tst-num">{formatMoneyWhole(o.amount_cents)}</Table.Td>
                <Table.Td>
                  {humanize(o.result)}
                  {o.answered_by && <span className="tst-muted"> ({o.answered_by})</span>}
                </Table.Td>
              </Table.Tr>
            ))}
          </Table.Tbody>
        </Table>
      )}
      {c.can_counter && (
        <Group mt="xs" align="end" data-testid="case-counter">
          <NumberInput
            size="xs"
            label="Counter-offer (dollars)"
            min={1}
            value={counter}
            onChange={setCounter}
            thousandSeparator=","
          />
          <Button
            size="xs"
            loading={busy}
            disabled={!(dollars > 0)}
            onClick={() => run({ kind: 'counter', amountCents: Math.round(dollars * 100) })}
          >
            Counter
          </Button>
          <Text size="xs" c="dimmed">
            {c.counters_left} counter{c.counters_left === 1 ? '' : 's'} left
          </Text>
        </Group>
      )}
      <Group mt="xs" gap="xs">
        <Text size="sm" data-testid="case-expert">
          {c.expert
            ? `An outside expert is instructed (${formatMoneyWhole(c.expert_fee_cents)}).`
            : 'No outside expert yet.'}
        </Text>
        {c.can_instruct_expert && (
          <Button
            size="xs"
            variant="default"
            loading={busy}
            onClick={() => run({ kind: 'expert' })}
            data-testid="instruct-expert"
          >
            Instruct an expert
          </Button>
        )}
      </Group>
    </div>
  );
}
