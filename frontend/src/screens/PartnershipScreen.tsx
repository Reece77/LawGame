import { ProfitSplit } from '../components/ProfitSplit';
import { RunBy } from '../components/RunBy';
import {
  Alert,
  Badge,
  Button,
  Card,
  Group,
  NumberInput,
  Select,
  SimpleGrid,
  Stack,
  Switch,
  Table,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router';
import { DataTable } from '../components/DataTable';
import { Loading, LoadError } from '../core/components/ScreenState';
import { useTableViews } from '../hooks/useTableViews';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import { formatDecimal, formatRange, formatYesNo } from '../lib/units';
import { useLabelledRows } from '../hooks/useLabelledRows';
import {
  usePartnership,
  usePartnershipAction,
  usePracticeLabels,
  type ApproachRow,
  type CandidateRow,
  type LateralRow,
  type Partnership,
  type PartnerRow,
  type Track,
  type VoteRow,
} from '../lib/api';
import {
  formatBpPercent,
  formatBpShort,
  formatMonths,
  formatMoneyWhole,
  formatRatio,
  humanize,
} from '../core/lib/format';
import { ConfirmModal } from '../components/ConfirmModal';
import { EnergyCost } from '../components/EnergyCost';
import { ForecastLine } from '../components/ForecastLine';
import { Glossed } from '../components/Term';
import { useCapitalCallPreview, useCounterPreview } from '../lib/previewsApi';

// The Partnership screen (spec 16; PT-M4): partners (points, comp, contribution, capital,
// a market band and a confidence label), the agreement and its votes, the December round
// (candidates and the comp round), approaches and departures, lateral partners, the revolver
// and the Explain panel for PEP. Every number arrives from the API; this screen only formats
// it and sends one action per button.

type Act = ReturnType<typeof usePartnershipAction>;
type Label = (key: string) => string;
const helper = createColumnHelper<GameTableFeatures, PartnerRow>();
const pct = (bp: number | null | undefined) =>
  bp === null || bp === undefined ? '—' : formatBpPercent(bp);
const money = (c: number | null | undefined) =>
  c === null || c === undefined ? '—' : formatMoneyWhole(c);
const dollars = (v: string | number) => Math.round(Number(v) * 100);

// PT-M30c (playtest A-15): the agreement's terms in words, not their keys. Display only: the
// engine owns every rule; the keys and their meanings are balance.yaml's `agreement` section.
const TERM_LABEL: Record<string, string> = {
  comp_system: 'Compensation system',
  two_tier: 'Two tiers (income partners)',
  voting: 'Voting',
  admission_bp: 'Votes cast to admit a partner',
  equity_lockstep_bp: 'Votes cast for equity at a lockstep firm',
  terms_bp: 'Votes cast to change the agreement',
  capital_call_bp: 'Votes cast for a capital call',
  deequity_bp: 'Votes cast to de-equitise a partner',
  track_years: 'Partnership track (class year)',
  mp_term_years: "Managing partner's term",
  retirement_age: 'Retirement age',
  notice_months: "A departing partner's notice",
  capital_share_bp: 'Capital kept, of target comp',
  draw_share_bp: 'Drawn across the year, of the budgeted share',
  retain_bp: "Held back as a reserve, of the year's profit",
};
const VALUE_LABEL: Record<string, string> = {
  per_capita: 'One partner, one vote',
  points: 'Weighted by points',
};
const termLabel = (term: string) => TERM_LABEL[term] ?? humanize(term);

function termValue(term: string, value: string | number | boolean): string {
  if (typeof value === 'boolean') return formatYesNo(value);
  if (typeof value === 'string') return VALUE_LABEL[value] ?? humanize(value);
  if (term.endsWith('_bp')) return formatBpPercent(value);
  if (term.endsWith('_months')) return formatMonths(value);
  if (term.endsWith('_years')) return `${value} years`;
  return String(value);
}

function Tile(props: { label: string; value: string; note?: string; testId?: string }) {
  return (
    <Card withBorder>
      <Text c="dimmed" size="sm">
        <Glossed text={props.label} />
      </Text>
      <Text size="xl" fw={600} data-testid={props.testId}>
        {props.value}
      </Text>
      {props.note && (
        <Text size="xs" c="dimmed">
          <Glossed text={props.note} prose />
        </Text>
      )}
    </Card>
  );
}

function Header({ p }: { p: Partnership }) {
  const w = p.whip;
  const band = (r: { lo: number; hi: number }) => formatRange(r.lo, r.hi);
  return (
    <SimpleGrid cols={{ base: 2, md: 6 }}>
      <Tile label="PEP (allocated, last year)" value={money(p.last_pep_cents)} testId="kpi-pep" />
      <Tile label="Allocated profit (last year)" value={money(p.last_profit_cents)} />
      <Tile label="Partners' capital" value={money(p.capital_cents)} />
      <Tile label="True-up owed" value={money(p.true_up_owed_cents)} />
      <Tile
        label="Managing partner"
        value={p.mp_name ?? '—'}
        note={p.term_ends_label ? `term ends ${p.term_ends_label}` : 'founding agreement'}
      />
      <Tile
        label="Whip count"
        value={`${band(w.supportive)} / ${band(w.neutral)} / ${band(w.restless)}`}
        note="supportive / neutral / restless"
        testId="whip"
      />
    </SimpleGrid>
  );
}

function ElectionChoice({ p, act }: { p: Partnership; act: Act }) {
  const [successor, setSuccessor] = useState<string | null>(null);
  if (!p.election_choice_pending) return null;
  const options = p.partners
    .filter((x) => x.klass === 'equity' && !x.is_you)
    .map((x) => ({ value: String(x.person_id), label: x.name }));
  return (
    <Alert color="red" title="You lost the election" data-testid="election-choice">
      <Text size="sm" mb="xs">
        <b>Stay</b>: you keep your seat, points and practice, the new managing partner runs the
        firm, and you stand again when their term ends. <b>Hand over</b>: you play the partner you
        choose from now on, and your old self stays as a senior partner. Nothing changes until you
        choose.
      </Text>
      <Group>
        <Button size="xs" onClick={() => act.mutate({ kind: 'election', choice: 'stay' })}>
          Stay as a partner
        </Button>
        <Select size="xs" placeholder="Successor" data={options} onChange={setSuccessor} />
        <Button
          size="xs"
          disabled={!successor}
          onClick={() =>
            act.mutate({ kind: 'election', choice: 'hand_over', successor_id: Number(successor) })
          }
        >
          Hand over and play them
        </Button>
      </Group>
    </Alert>
  );
}

/** B-2: the next election, when it is near or the partners could force one. */
function ElectionNotice({ p }: { p: Partnership }) {
  const e = p.election;
  if (!e || (!e.soon && !e.petition)) return null;
  return (
    <Alert
      color={e.due || e.petition ? 'orange' : 'yellow'}
      title={
        e.due
          ? 'The managing partner is elected when you press Continue'
          : e.soon
            ? `The managing partner is elected in ${formatMonths(e.months_left)} (${e.ends_label})`
            : 'The partners may petition for an election'
      }
      data-testid="election-notice"
    >
      <Text size="sm">
        <Glossed text={e.rule} prose />
      </Text>
      {e.vote && <ForecastLine vote={e.vote} testId="election-forecast" />}
    </Alert>
  );
}

function partnerColumns(p: Partnership, act: Act, practice: Label) {
  const modified = p.comp_system === 'modified_lockstep';
  const committee = p.comp_system === 'committee';
  return helper.columns([
    helper.accessor('name', {
      header: 'Partner',
      sortFn: 'alphanumeric',
      cell: ({ row }) => (
        <>
          {row.original.name}
          {row.original.is_you && (
            <Badge size="xs" ml={6} variant="light">
              You
            </Badge>
          )}
          {row.original.is_mp && (
            <Badge size="xs" ml={6} color="grape" variant="light">
              MP
            </Badge>
          )}
        </>
      ),
    }),
    helper.accessor((r) => practice(r.practice), {
      id: 'practice',
      header: 'Practice',
      sortFn: 'alphanumeric',
    }),
    helper.accessor('klass', { id: 'class', header: 'Class', sortFn: 'alphanumeric' }),
    helper.accessor('points', {
      header: 'Points',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{c.getValue()}</span>,
    }),
    helper.accessor((r) => r.comp_last_cents ?? -1, {
      id: 'comp',
      header: 'Comp (last)',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{money(c.row.original.comp_last_cents)}</span>,
    }),
    helper.accessor((r) => r.projected_comp_cents ?? -1, {
      id: 'projected',
      header: 'Projected',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{money(c.row.original.projected_comp_cents)}</span>,
    }),
    helper.accessor((r) => r.drawn_ytd_cents ?? -1, {
      id: 'drawn',
      header: 'Drawn',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{money(c.row.original.drawn_ytd_cents)}</span>,
    }),
    helper.accessor((r) => r.contribution_bp ?? -1, {
      id: 'contribution',
      header: 'Contribution',
      sortFn: 'basic',
      cell: (c) => <span className="tst-num">{pct(c.row.original.contribution_bp)}</span>,
    }),
    helper.accessor((r) => r.capital_cents ?? -1, {
      id: 'capital',
      header: 'Capital / required',
      sortFn: 'basic',
      cell: (c) => (
        <span className="tst-num">
          {money(c.row.original.capital_cents)} / {money(c.row.original.capital_required_cents)}
        </span>
      ),
    }),
    helper.accessor((r) => r.market_band.hi, {
      id: 'market',
      header: 'Market band',
      sortFn: 'basic',
      cell: (c) => (
        <span className="tst-num">
          {formatRange(money(c.row.original.market_band.lo), money(c.row.original.market_band.hi))}
        </span>
      ),
    }),
    helper.accessor('confidence_label', {
      id: 'confidence',
      header: 'Confidence',
      sortFn: 'alphanumeric',
      cell: (c) => {
        const r = c.row.original;
        return r.is_mp ? (
          '—'
        ) : (
          <>
            {r.confidence_label}{' '}
            <span className="tst-muted">
              (about {formatRange(r.confidence_range.lo, r.confidence_range.hi)})
            </span>
          </>
        );
      },
    }),
    helper.display({
      id: 'guarantee',
      header: 'Guarantee',
      cell: (c) =>
        c.row.original.guarantee_until_label
          ? `${money(c.row.original.guarantee_cents)} to ${c.row.original.guarantee_until_label}`
          : '—',
    }),
    helper.display({
      id: 'actions',
      header: '',
      cell: ({ row }) => {
        const r = row.original;
        if (r.is_you) return null;
        return (
          <Group gap={4} wrap="nowrap">
            <Button
              size="compact-xs"
              variant="light"
              disabled={r.lobbied || act.isPending}
              onClick={() => act.mutate({ kind: 'lobby', person_id: r.person_id })}
            >
              {r.lobbied ? 'Spoken to' : 'Lobby'}
            </Button>
            {p.december && r.klass === 'equity' && (modified || committee) && (
              <Select
                size="xs"
                w={110}
                aria-label={`Comp round for ${r.name}`}
                value={String(modified ? r.gate_steps : r.adjust_bp)}
                data={
                  modified
                    ? ['-1', '0', '1', '2'].map((v) => ({ value: v, label: `${v} steps` }))
                    : ['-3000', '-1500', '0', '1500', '3000'].map((v) => ({
                        value: v,
                        label: formatBpShort(Number(v)),
                      }))
                }
                onChange={(v) =>
                  v !== null &&
                  act.mutate({
                    kind: 'comp_round',
                    person_id: r.person_id,
                    gate_steps: modified ? Number(v) : 0,
                    adjust_bp: modified ? 0 : Number(v),
                  })
                }
              />
            )}
          </Group>
        );
      },
    }),
  ]);
}

function Partners({ p, act, practice }: { p: Partnership; act: Act; practice: Label }) {
  const columns = useMemo(
    () => partnerColumns(p, act, practice),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [p.comp_system, p.december, act.isPending, practice],
  );
  const views = useTableViews('partners');
  const labelled = useLabelledRows(p.partners, columns);
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: labelled,
    getRowId: (r) => String(r.person_id),
    ...views.tableProps,
  });
  return (
    <Card withBorder>
      <Title order={4} mb="xs">
        Partners
      </Title>
      <Text size="xs" c="dimmed" mb="xs">
        Lobbying is one conversation a partner a month
        <EnergyCost action="lobby" />: it moves their vote on this month&apos;s motions.
      </Text>
      <div data-testid="partners-table">
        <DataTable
          views={views}
          table={table}
          label="Partners"
          rowTestId="partner-row"
          empty="The firm has no partners."
        />
      </div>
    </Card>
  );
}

function Explain({ p }: { p: Partnership }) {
  const e = p.explain;
  return (
    <Card withBorder data-testid="explain">
      <Title order={4} mb="xs">
        <Glossed text="Explain: PEP = RPL × margin × leverage" />
      </Title>
      <Text size="sm">
        <Glossed
          prose
          text={`PEP ${money(e.pep_cents)} = RPL ${money(e.rpl_cents)} × margin ${pct(e.margin_bp)} × leverage ${e.leverage === null ? '—' : formatRatio(e.leverage)}`}
        />
      </Text>
      <Text size="sm" c="dimmed">
        <Glossed
          prose
          text={`RPL = ${e.hours_per_lawyer === null ? '—' : Math.round(e.hours_per_lawyer)} hours per lawyer × ${money(e.average_rate_cents)} an hour × realisation ${pct(e.realisation_bp)} × collection ${pct(e.collection_bp)} (trailing twelve months; ${formatDecimal(e.lawyers)} lawyers, ${formatDecimal(e.equity_partners)} equity partners)`}
        />
      </Text>
    </Card>
  );
}

function Votes({ p, act }: { p: Partnership; act: Act }) {
  if (p.votes.length === 0) return null;
  return (
    <Card withBorder>
      <Title order={4} mb="xs">
        Votes
      </Title>
      <Table data-testid="votes">
        <Table.Thead>
          <Table.Tr>
            <Table.Th>Motion</Table.Th>
            <Table.Th>Status</Table.Th>
            <Table.Th>For (expected or cast)</Table.Th>
            <Table.Th>Needed</Table.Th>
            <Table.Th />
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {p.votes.map((v: VoteRow) => (
            <Table.Tr key={v.vote_id} data-testid={`vote-${v.kind}`}>
              <Table.Td>{v.title}</Table.Td>
              <Table.Td>
                {v.outcome ?? (v.verdict ? `${v.status}, ${v.verdict}` : v.status)}
              </Table.Td>
              <Table.Td>
                {v.predicted_yes
                  ? `${formatRange(v.predicted_yes.lo, v.predicted_yes.hi)} of ${v.total_weight} expected${v.voters ? ` (${v.voters} equity partners vote)` : ''}`
                  : v.kind === 'election'
                    ? `${v.yes_weight} for the sitting managing partner, ${v.no_weight} against`
                    : `${v.yes_weight} for, ${v.no_weight} against`}
              </Table.Td>
              <Table.Td>{v.status === 'open' ? formatDecimal(v.needed_weight) : ''}</Table.Td>
              <Table.Td>
                {v.status === 'open' && (
                  <Button
                    size="compact-xs"
                    variant="subtle"
                    onClick={() => act.mutate({ kind: 'withdraw', vote_id: v.vote_id })}
                  >
                    Withdraw
                  </Button>
                )}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
      <Text size="xs" c="dimmed">
        Votes are counted when you press Continue. An expected range holds about four times in five.
      </Text>
    </Card>
  );
}

function Agreement({ p, act }: { p: Partnership; act: Act }) {
  const [term, setTerm] = useState<string | null>(null);
  const [value, setValue] = useState('');
  const [call, setCall] = useState<string | number>(100000);
  const [confirming, setConfirming] = useState(false);
  const { slug = '' } = useParams();
  const preview = useCapitalCallPreview(slug, dollars(call), confirming);
  const parse = (t: string, v: string): string | number | boolean => {
    const current = p.agreement.find((x) => x.term === t)?.value;
    if (typeof current === 'boolean') return v === 'true' || v === 'yes';
    if (typeof current === 'number') return Number(v);
    return v;
  };
  return (
    <Card withBorder data-testid="agreement">
      <Title order={4} mb="xs">
        The partnership agreement
      </Title>
      <Table>
        <Table.Tbody>
          {p.agreement.map((t) => (
            <Table.Tr key={t.term}>
              <Table.Td>
                <Glossed text={termLabel(t.term)} />
              </Table.Td>
              <Table.Td>
                <Glossed text={termValue(t.term, t.value)} prose />
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
      <Group mt="sm" align="end">
        <Select
          label="Change a term"
          size="xs"
          data={p.agreement.map((t) => ({ value: t.term, label: termLabel(t.term) }))}
          value={term}
          onChange={setTerm}
        />
        <TextInput
          label="New value"
          size="xs"
          value={value}
          onChange={(e) => setValue(e.currentTarget.value)}
        />
        <Button
          size="xs"
          disabled={!term || !value}
          onClick={() => term && act.mutate({ kind: 'terms', term, value: parse(term, value) })}
        >
          Put to a vote
          <EnergyCost action="propose_terms" />
        </Button>
      </Group>
      <Group mt="sm" align="end">
        <NumberInput label="Capital call ($)" size="xs" value={call} onChange={setCall} min={1} />
        <Button
          size="xs"
          disabled={dollars(call) <= 0}
          onClick={() => setConfirming(true)}
          data-testid="call-capital"
        >
          Call capital…
        </Button>
        <ConfirmModal
          opened={confirming}
          title={`A capital call of ${money(dollars(call))}`}
          confirm="Put it to a vote"
          onClose={() => setConfirming(false)}
          onConfirm={() =>
            act.mutate(
              { kind: 'capital_call', amount_cents: dollars(call) },
              { onSettled: () => setConfirming(false) },
            )
          }
          pending={act.isPending}
          ready={preview.data !== undefined}
          refusal={preview.data?.refusal ?? preview.error?.message}
          testId="capital-call"
        >
          <Text size="sm">
            The equity partners vote on it when you press Continue. If it passes, they pay it in by
            points and the cash reaches the firm that month; if it fails, nothing is paid.
          </Text>
          {preview.data && !preview.data.refusal && (
            <Text size="sm">
              Your own share: <b>{money(preview.data.your_share_cents)}</b>. It takes{' '}
              {preview.data.energy} energy.
            </Text>
          )}
          {preview.data?.vote && (
            <ForecastLine vote={preview.data.vote} testId="capital-call-forecast" />
          )}
        </ConfirmModal>
        <Switch
          label="Draws suspended"
          checked={p.draws_suspended}
          onChange={(e) => act.mutate({ kind: 'draws', suspended: e.currentTarget.checked })}
        />
      </Group>
    </Card>
  );
}

function Candidates({ p, act }: { p: Partnership; act: Act }) {
  if (p.candidates.length === 0) return null;
  return (
    <Card withBorder>
      <Title order={4} mb="xs">
        The December vote {p.december ? '' : '(proposals open in December)'}
      </Title>
      <Table data-testid="candidates">
        <Table.Thead>
          <Table.Tr>
            <Table.Th>Candidate</Table.Th>
            <Table.Th>Level</Table.Th>
            <Table.Th>Sponsor</Table.Th>
            <Table.Th>Rating</Table.Th>
            <Table.Th>Business development</Table.Th>
            <Table.Th>Practice need</Table.Th>
            <Table.Th>Proposal</Table.Th>
          </Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {p.candidates.map((c: CandidateRow) => (
            <Table.Tr key={c.person_id}>
              <Table.Td>
                {c.name}
                {c.moving_on_label && (
                  <Text size="xs" c="red">
                    told to move on: leaves by {c.moving_on_label}
                  </Text>
                )}
              </Table.Td>
              <Table.Td>
                <Glossed text={humanize(c.level)} prose />
              </Table.Td>
              <Table.Td>{c.sponsor_name ?? '—'}</Table.Td>
              <Table.Td>{c.rating}</Table.Td>
              <Table.Td>
                {formatRange(c.business_development.lo, c.business_development.hi)}
              </Table.Td>
              <Table.Td>
                {c.practice_need_bp == null ? 'no month played yet' : pct(c.practice_need_bp)}
              </Table.Td>
              <Table.Td>
                {c.proposed ? (
                  humanize(c.proposed)
                ) : (
                  <Group gap={4}>
                    {c.tracks.map((t) => (
                      <Button
                        key={t}
                        size="compact-xs"
                        variant="light"
                        disabled={!p.december}
                        data-testid={`propose-${c.person_id}-${t}`}
                        onClick={() =>
                          act.mutate({ kind: 'propose', person_id: c.person_id, track: t as Track })
                        }
                      >
                        {humanize(t)}
                      </Button>
                    ))}
                  </Group>
                )}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
    </Card>
  );
}

/** A-11, B-1: a counter's terms and what it does to the odds, before it is made. */
function CounterModal(props: {
  approach: ApproachRow;
  compCents: number;
  act: Act;
  onClose: () => void;
}) {
  const { slug = '' } = useParams();
  const { approach: a, compCents, act, onClose } = props;
  const preview = useCounterPreview(slug, a.approach_id, compCents, 1);
  const c = preview.data;
  return (
    <ConfirmModal
      opened
      title={`Counter ${a.suitor}'s offer to ${a.name}`}
      confirm="Make the counter"
      onClose={onClose}
      onConfirm={() =>
        act.mutate(
          {
            kind: 'counter',
            approach_id: a.approach_id,
            comp_cents: compCents,
            guarantee_years: 1,
          },
          { onSettled: onClose },
        )
      }
      pending={act.isPending}
      ready={c !== undefined}
      refusal={c?.refusal ?? preview.error?.message}
      testId="counter-confirm"
    >
      {c && (
        <>
          <Text size="sm">
            {c.name} gets <b>{money(c.raise_cents)}</b> a year more, guaranteed until{' '}
            {c.guarantee_until_label ?? 'no date'}. {c.suitor} offers {money(c.offer_comp_cents)} a
            year. It is paid only if they stay; they answer by {c.answer_by_label}. It takes{' '}
            {c.energy} energy.
          </Text>
          <Text size="sm" data-testid="counter-effect">
            Now: <b>{c.stay_before}</b>. With this counter: <b>{c.stay_after}</b>.
          </Text>
        </>
      )}
    </ConfirmModal>
  );
}

function Approaches({ p, act, practice }: { p: Partnership; act: Act; practice: Label }) {
  const { slug = '' } = useParams();
  const [comp, setComp] = useState<Record<number, string | number>>({});
  const [countering, setCountering] = useState<ApproachRow | null>(null);
  return (
    <Card withBorder data-testid="approaches">
      <Title order={4} mb="xs">
        Approaches and departures
      </Title>
      <Text size="xs" c="dimmed" mb="xs">
        Partners are here. Rivals&apos; approaches to associates and staff are on{' '}
        <Link to={`/game/${slug}/market`}>the Market screen</Link>.
      </Text>
      {p.approaches.length === 0 && p.departures.length === 0 && (
        <Text c="dimmed" size="sm">
          No approaches or departures.
        </Text>
      )}
      <Stack gap="xs">
        {p.approaches.map((a: ApproachRow) => (
          <Group key={a.approach_id} align="end" data-testid={`approach-${a.approach_id}`}>
            <Text size="sm">
              {a.suitor} offers {a.name} {money(a.offer_comp_cents)} a year ({a.guarantee_years}{' '}
              {a.guarantee_years === 1 ? 'year' : 'years'} guaranteed); answer by{' '}
              {a.respond_by_label}. {a.status}, {a.stay_label}.
            </Text>
            {(a.status === 'open' || a.status === 'countered') && (
              <>
                <NumberInput
                  size="xs"
                  w={170}
                  min={0}
                  label="Counter: $ a year more, 1 year guaranteed"
                  aria-label={`Counter for ${a.name} ($ a year more)`}
                  value={comp[a.approach_id] ?? 100000}
                  onChange={(v) => setComp({ ...comp, [a.approach_id]: v })}
                />
                <Button
                  size="xs"
                  data-testid={`counter-${a.approach_id}`}
                  onClick={() => setCountering(a)}
                >
                  {a.status === 'countered' ? 'Counter again…' : 'Counter…'}
                </Button>
              </>
            )}
          </Group>
        ))}
        {countering && (
          <CounterModal
            approach={countering}
            compCents={dollars(comp[countering.approach_id] ?? 100000)}
            act={act}
            onClose={() => setCountering(null)}
          />
        )}
        {act.error && act.variables?.kind === 'counter' && (
          <Alert color="red" title="The counter was refused" data-testid="counter-error">
            {act.error.message}
          </Alert>
        )}
        {p.departures.map((d) => (
          <Text key={`${d.person_id}-${d.label}`} size="sm" data-testid="departure">
            {d.label}: {d.name} ({practice(d.practice)}) left for {d.destination ?? 'outside'} (
            {humanize(d.reason)}); leaves {d.leave_label}; {d.clients_following} clients following.
          </Text>
        ))}
      </Stack>
    </Card>
  );
}

function Laterals({ p, act, practice: label }: { p: Partnership; act: Act; practice: Label }) {
  const [practice, setPractice] = useState<string | null>(null);
  return (
    <Card withBorder data-testid="laterals">
      <Title order={4} mb="xs">
        <Glossed text="Lateral partners" />
      </Title>
      <Group align="end" mb="sm">
        <Select
          size="xs"
          label="Practice"
          data={p.practices.map((x) => ({ value: x.key, label: x.label }))}
          value={practice}
          onChange={setPractice}
        />
        <Button
          size="xs"
          disabled={!practice}
          onClick={() => practice && act.mutate({ kind: 'lateral_search', practice })}
        >
          Engage a recruiter
          <EnergyCost action="lateral_search" />
        </Button>
      </Group>
      <Table>
        <Table.Tbody>
          {p.laterals.map((c: LateralRow) => (
            <Table.Tr key={c.person_id}>
              <Table.Td>
                {c.name} ({label(c.practice)})
              </Table.Td>
              <Table.Td>
                book {formatRange(money(c.book.lo), money(c.book.hi))}
                {c.diligence && ` · ${c.clients.length} clients, ${c.conflicts} conflicts`}
              </Table.Td>
              <Table.Td>
                asks {money(c.ask_cents)}, {c.guarantee_ask_years} years guaranteed
              </Table.Td>
              <Table.Td>{c.status}</Table.Td>
              <Table.Td>
                {c.status === 'open' && (
                  <Group gap={4}>
                    {!c.diligence && (
                      <Button
                        size="compact-xs"
                        variant="light"
                        onClick={() => act.mutate({ kind: 'diligence', person_id: c.person_id })}
                      >
                        Diligence
                        <EnergyCost action="diligence" />
                      </Button>
                    )}
                    <Button
                      size="compact-xs"
                      onClick={() =>
                        act.mutate({
                          kind: 'lateral_offer',
                          person_id: c.person_id,
                          comp_cents: c.ask_cents,
                          guarantee_years: c.guarantee_ask_years,
                          equity: true,
                        })
                      }
                    >
                      Offer the ask
                    </Button>
                  </Group>
                )}
              </Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
    </Card>
  );
}

// PT-M30f (issue 70, A-14): what each covenant compares, and what keeps the firm inside it
const COVENANT_HELP: Record<string, string> = {
  leverage:
    'It caps the loan at a share of the last twelve months’ fees: collect bills faster, cut costs or repay.',
  'partner capital':
    'It wants partners’ capital to be at least a share of what is drawn: call capital, or repay from cash.',
  'partner departures':
    'It counts the books of partners who leave against the firm’s fees: keep the partners, or repay.',
};

export function RevolverCard({ p, act }: { p: Partnership; act?: Act }) {
  const r = p.revolver;
  return (
    <Card withBorder data-testid="revolver">
      <Title order={4} mb="xs">
        <Glossed text="Revolver" /> {r.called && <Badge color="red">called</Badge>}
      </Title>
      <Text size="sm">
        Drawn {money(r.drawn_cents)} of a {money(r.facility_cents)} facility; headroom{' '}
        {money(r.headroom_cents)}; {pct(r.rate_bp)} a year.
        {r.breach_months > 0 && ` Covenant breached for ${r.breach_months} months.`}
      </Text>
      {r.covenants.map((c) => (
        <Text key={c.name} size="sm" c={c.holds ? (c.near ? 'yellow' : undefined) : 'red'}>
          <Glossed text={humanize(c.name)} prose />: {money(c.value_cents)}{' '}
          {c.floor ? 'at least' : 'at most'} {money(c.limit_cents)}
        </Text>
      ))}
      {r.forecast && (
        <Text size="sm" c="orange" data-testid="cfo-forecast">
          Forecast: on the last months&apos; trend the {r.forecast.covenant} covenant breaks in
          about {r.forecast.months} month{r.forecast.months === 1 ? '' : 's'} (
          {money(r.forecast.drawn_cents)} drawn by then). A breach raises the rate and can end with
          the bank calling the loan.{' '}
          {COVENANT_HELP[r.forecast.covenant] ??
            'Collect bills faster, cut costs or call capital to stay inside it.'}
        </Text>
      )}
      {act && r.drawn_cents > 0 && (
        <Button
          mt="xs"
          size="xs"
          variant="light"
          onClick={() =>
            act.mutate({
              kind: 'repay',
              amount_cents: Math.min(r.drawn_cents, Math.max(0, p.cash_cents)),
            })
          }
        >
          Repay from cash
        </Button>
      )}
    </Card>
  );
}

export function PartnershipScreen() {
  const { slug = '' } = useParams();
  const query = usePartnership(slug);
  const act = usePartnershipAction(slug);
  const practice = usePracticeLabels(slug);
  const p = query.data;
  return (
    <Stack>
      <Title order={2}>Partnership</Title>
      <RunBy slug={slug} areas={['laterals', 'development']} />
      {act.error && <Alert color="red">{act.error.message}</Alert>}
      {query.isError ? (
        <LoadError title="The partnership could not be read" error={query.error} />
      ) : !p ? (
        <Loading />
      ) : (
        <>
          <Header p={p} />
          <ProfitSplit split={p.last_split} />
          <ElectionChoice p={p} act={act} />
          <ElectionNotice p={p} />
          {!p.you_are_mp && (
            <Alert color="yellow" data-testid="not-mp">
              You are not managing partner: your practice and your votes are yours, the firm's
              decisions are not.
            </Alert>
          )}
          <Partners p={p} act={act} practice={practice} />
          <Explain p={p} />
          <Votes p={p} act={act} />
          <Candidates p={p} act={act} />
          <SimpleGrid cols={{ base: 1, md: 2 }}>
            <Approaches p={p} act={act} practice={practice} />
            <RevolverCard p={p} act={act} />
          </SimpleGrid>
          <Laterals p={p} act={act} practice={practice} />
          <Agreement p={p} act={act} />
        </>
      )}
    </Stack>
  );
}
