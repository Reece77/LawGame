import {
  Alert,
  Badge,
  Button,
  Group,
  NumberInput,
  NativeSelect,
  Select,
  SimpleGrid,
  Stack,
  Text,
  Title,
  Table,
} from '@mantine/core';
import { createColumnHelper, useTable } from '@tanstack/react-table';
import { useState } from 'react';
import { useParams } from 'react-router';
import { ConfirmModal } from '../components/ConfirmModal';
import { useOfficePreview, type OfficePreview, type OpenOfficeBody } from '../lib/previewsApi';
import { DataTable } from '../components/DataTable';
import {
  useCloseOffice,
  useMoveLawyer,
  useOfferContracts,
  useOffices,
  useOpenOffice,
  usePracticeMarket,
  useSeekAdmission,
  type CityRow,
  type OfficeLawyer,
  type OfficeRow,
  type Offices,
} from '../lib/api';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatMoneyWhole, formatMonths, formatWhole, humanize } from '../core/lib/format';
import { formatPct } from '../lib/units';
import { gameTableFeatures, type GameTableFeatures } from '../lib/table';
import { formatLocalWhole } from '../lib/currency';
import { Glossed } from '../components/Term';

// Offices (spec 8.8, 11.1, 5.7; PT-M11): the firm's offices with their leases, headcount,
// managing partner, local clients and P&L; the cities it may open in; each office's bar rules;
// admissions; and the UK path's training contracts and trainees. Every number is the API's.

const num = (v: number | string) => <span className="tst-num">{v}</span>;

const officeHelper = createColumnHelper<GameTableFeatures, OfficeRow>();
const officeColumns = officeHelper.columns([
  officeHelper.accessor('label', { header: 'Office', sortFn: 'alphanumeric' }),
  officeHelper.accessor('how', { header: 'Opened by', cell: (c) => humanize(c.getValue()) }),
  officeHelper.accessor('presence', {
    header: 'Presence',
    cell: (c) => (c.getValue() === 'home' ? 'home' : humanize(c.getValue())),
  }),
  // PT-M22: the jurisdiction it chose (the DIFC or onshore UAE, say)
  officeHelper.accessor('jurisdiction_label', {
    header: 'Jurisdiction',
    cell: (c) => (c.getValue() ? <Glossed text={c.getValue() ?? ''} prose /> : '—'),
  }),
  officeHelper.accessor('currency', { header: 'Currency' }),
  officeHelper.accessor('opened', { header: 'Since' }),
  officeHelper.accessor('lawyers', {
    header: 'Lawyers',
    sortFn: 'basic',
    cell: (c) => num(formatWhole(c.getValue())),
  }),
  officeHelper.accessor('seats', {
    header: 'Seats',
    cell: (c) => num(c.getValue() ?? '—'),
  }),
  officeHelper.accessor('rent_cents', {
    header: 'Rent / month',
    cell: (c) => num(c.getValue() === null ? 'per head' : formatMoneyWhole(c.getValue() ?? 0)),
  }),
  officeHelper.accessor('lease_months_left', {
    header: 'Lease left',
    cell: (c) => num(c.getValue() === null ? '—' : formatMonths(c.getValue() ?? 0)),
  }),
  officeHelper.accessor('managing_partner', {
    header: 'Office MP',
    cell: (c) => c.getValue() ?? '—',
  }),
  officeHelper.accessor('clients', { header: 'Clients', cell: (c) => num(c.getValue()) }),
  officeHelper.accessor((r) => r.pnl.year_fees_cents, {
    id: 'fees',
    header: 'Fees (12 months)',
    sortFn: 'basic',
    cell: (c) => num(formatMoneyWhole(c.getValue())),
  }),
  officeHelper.accessor((r) => r.pnl.year_profit_cents, {
    id: 'profit',
    header: 'Profit (12 months, $)',
    sortFn: 'basic',
    cell: (c) => num(formatMoneyWhole(c.getValue())),
  }),
  // PT-M19: an office abroad's profit in its own currency beside the dollar figure
  officeHelper.accessor((r) => r.local?.year_profit ?? null, {
    id: 'local_profit',
    header: 'Profit (12 months, local)',
    cell: ({ row }) =>
      num(
        row.original.local
          ? formatLocalWhole(row.original.local.year_profit, row.original.local.currency)
          : '—',
      ),
  }),
  officeHelper.accessor((r) => r.pnl.month_profit_cents, {
    id: 'month',
    header: 'Last month',
    sortFn: 'basic',
    cell: (c) => num(formatMoneyWhole(c.getValue())),
  }),
]);

const cityHelper = createColumnHelper<GameTableFeatures, CityRow>();
const cityColumns = cityHelper.columns([
  cityHelper.accessor('label', {
    header: 'City',
    sortFn: 'alphanumeric',
    cell: ({ row }) => (
      <span>
        {row.original.label}
        {row.original.is_home && (
          <Badge ml="xs" size="xs" variant="light">
            Home
          </Badge>
        )}
        {row.original.has_office && !row.original.is_home && (
          <Badge ml="xs" size="xs" variant="light" color="green">
            Office
          </Badge>
        )}
      </span>
    ),
  }),
  cityHelper.accessor('market', { header: 'Jurisdiction' }),
  cityHelper.accessor('jurisdiction_label', {
    header: 'Bar',
    cell: (c) => <Glossed text={c.getValue() ?? ''} prose />,
  }),
  cityHelper.accessor('currency', { header: 'Currency' }),
  cityHelper.accessor((r) => r.presence.map(humanize).join(', '), {
    id: 'presence',
    header: 'Presence open',
  }),
  cityHelper.accessor('fx_index_pct', {
    header: 'Prices in $ vs 2005',
    cell: (c) => num(formatPct(c.getValue())),
  }),
  cityHelper.accessor('demand_pct', {
    header: 'Market',
    sortFn: 'basic',
    cell: (c) => num(formatPct(c.getValue())),
  }),
  cityHelper.accessor('rate_pct', { header: 'Rates', cell: (c) => num(formatPct(c.getValue())) }),
  cityHelper.accessor('pay_pct', { header: 'Pay', cell: (c) => num(formatPct(c.getValue())) }),
  cityHelper.accessor('rent_per_seat_cents', {
    header: 'Rent / seat',
    cell: (c) => num(formatMoneyWhole(c.getValue())),
  }),
  cityHelper.accessor((r) => r.rivals.map((f) => f.name).join(', '), {
    id: 'rivals',
    header: 'Firms there',
  }),
]);

const lawyerHelper = createColumnHelper<GameTableFeatures, OfficeLawyer>();

function OfficesTable({ o }: { o: Offices }) {
  const table = useTable({
    features: gameTableFeatures,
    columns: officeColumns,
    data: o.offices,
    getRowId: (r) => String(r.id),
  });
  return (
    <div className="tst-panel" data-testid="offices-table">
      <h3 className="tst-ptitle">Offices</h3>
      <DataTable table={table} label="Offices" rowTestId="office-row" />
      {o.offices
        .filter((r) => (r.refused ?? []).length > 0)
        .map((r) => (
          <div key={r.id} data-testid={`office-refused-${r.id}`}>
            <Text size="sm" fw={600} mt="xs">
              {r.label}: work it could not take in the last year
            </Text>
            {(r.refused ?? []).map((line) => (
              <Text key={line} size="xs">
                <Glossed text={line} prose />
              </Text>
            ))}
          </div>
        ))}
      <Text size="xs" c="dimmed" mt="xs">
        Lease liabilities {formatMoneyWhole(o.lease_liabilities_cents)} · leases run{' '}
        {o.lease_months} months · fit-out {formatMoneyWhole(o.fit_out_per_seat_cents)} a seat
      </Text>
    </div>
  );
}

function CitiesTable({ o }: { o: Offices }) {
  const table = useTable({
    features: gameTableFeatures,
    columns: cityColumns,
    data: o.cities,
    getRowId: (r) => r.key,
  });
  return (
    <div className="tst-panel" data-testid="cities-table">
      <h3 className="tst-ptitle">Cities</h3>
      <DataTable table={table} label="Cities" />
    </div>
  );
}

// PT-M22: each city's jurisdictions (ADR PT-0022 12) with the presence types open now, the
// local court and arbitral seat, and whether its courts need a local advocate
function JurisdictionsPanel({ o }: { o: Offices }) {
  // every city whose rules are more than one jurisdiction's plain full practice
  const plain = (c: CityRow) =>
    (c.choices ?? []).length <= 1 &&
    (c.choices ?? []).every(
      (j) => !j.advocate && j.presence.length === 1 && j.presence[0] === 'full_practice',
    );
  const cities = o.cities.filter((c) => !plain(c));
  if (cities.length === 0) return null;
  return (
    <div className="tst-panel" data-testid="jurisdictions-panel">
      <h3 className="tst-ptitle">
        <Glossed text="Jurisdictions" />
      </h3>
      <Stack gap="xs">
        {cities.map((c) => (
          <div key={c.key} data-testid={`choices-${c.key}`}>
            <Text size="sm" fw={600}>
              {c.label}
            </Text>
            {(c.choices ?? []).map((j) => (
              <Text key={j.key} size="sm" data-testid={`choice-${j.key}`}>
                <Glossed text={j.label} prose />:{' '}
                {j.presence.map(humanize).join(', ') || 'no foreign firm now'}
                {j.court ? ` · courts: ${j.court}` : ''}
                {j.arbitration ? ` · arbitration: ${j.arbitration}` : ''}
                {j.advocate ? ' · cases argued by a local advocate' : ''}
              </Text>
            ))}
          </div>
        ))}
      </Stack>
    </div>
  );
}

// PT-M21: each city's presence types now, in each of its jurisdictions, with their limits
function PresenceLimits({ o }: { o: Offices }) {
  const shown = o.cities.filter(
    (c) =>
      !c.is_home &&
      (c.options ?? []).some((x) => x.limits.length > 0 || (c.options ?? []).length > 1),
  );
  if (shown.length === 0) return null;
  return (
    <div className="tst-panel" data-testid="presence-limits">
      <h3 className="tst-ptitle">Presence and limits</h3>
      <Stack gap={4}>
        {shown.map((c) => (
          <div key={c.key} data-testid={`limits-${c.key}`}>
            <Text size="sm" fw={600}>
              {c.label}
            </Text>
            {(c.options ?? []).map((x) => (
              <Text size="sm" key={`${x.jurisdiction}-${x.type}`} ml="sm">
                {humanize(x.type)}
                {(c.jurisdictions ?? []).length > 1 && ` (${x.jurisdiction_label})`}
                {x.limits.length > 0 ? `: ${x.limits.join('; ')}` : ': no limits'}
                {x.licence_cost_cents !== null &&
                  ` (licence ${formatMoneyWhole(x.licence_cost_cents)})`}
              </Text>
            ))}
          </div>
        ))}
      </Stack>
    </div>
  );
}

/** C-2: an office's cost, people and presence, before the lease is signed. */
function OfficeTerms({ t, seats }: { t: OfficePreview; seats: string }) {
  const short = t.cash_at_signing_cents > t.cash_cents;
  return (
    <Table data-testid="office-terms">
      <Table.Tbody>
        <Table.Tr>
          <Table.Td>Who</Table.Td>
          <Table.Td>{t.who}</Table.Td>
        </Table.Tr>
        <Table.Tr>
          <Table.Td>Space</Table.Td>
          <Table.Td>{seats} seats</Table.Td>
        </Table.Tr>
        {t.presence && (
          <Table.Tr>
            <Table.Td>Presence</Table.Td>
            <Table.Td data-testid="office-terms-presence">
              {humanize(t.presence)}
              {t.jurisdiction_label && ` (${t.jurisdiction_label})`}
              {t.limits.map((x) => (
                <Text size="xs" c="dimmed" key={x}>
                  {x}
                </Text>
              ))}
            </Table.Td>
          </Table.Tr>
        )}
        <Table.Tr>
          <Table.Td>Rent</Table.Td>
          <Table.Td>
            {formatMoneyWhole(t.rent_cents)} a month for {formatMonths(t.lease_months)} (
            {formatMoneyWhole(t.lease_total_cents)} in all)
          </Table.Td>
        </Table.Tr>
        <Table.Tr>
          <Table.Td>Paid now</Table.Td>
          <Table.Td data-testid="office-terms-cash">
            {formatMoneyWhole(t.cash_at_signing_cents)}: fit-out {formatMoneyWhole(t.fit_out_cents)}
            {t.licence_cost_cents > 0 && `, licence ${formatMoneyWhole(t.licence_cost_cents)}`}
            <Text size="xs" c={short ? 'red' : 'dimmed'}>
              {short ? 'More than' : 'From'} the {formatMoneyWhole(t.cash_cents)} of cash in hand,
              before any recruiter&apos;s fee
            </Text>
          </Table.Td>
        </Table.Tr>
        {t.licence_months !== null && (
          <Table.Tr>
            <Table.Td>Licence</Table.Td>
            <Table.Td>takes {formatMonths(t.licence_months)}</Table.Td>
          </Table.Tr>
        )}
        <Table.Tr>
          <Table.Td>Your time</Table.Td>
          <Table.Td>{t.energy} energy</Table.Td>
        </Table.Tr>
      </Table.Tbody>
    </Table>
  );
}

function OpenForm({ o, slug }: { o: Offices; slug: string }) {
  const open = useOpenOffice(slug);
  const practices = usePracticeMarket(slug).data ?? [];
  const cities = o.cities.filter((c) => !c.has_office && !c.is_home);
  const [city, setCity] = useState<string | null>(null);
  const [how, setHow] = useState<string>('team_lift');
  const [seats, setSeats] = useState<string>(String(o.seat_sizes[1] ?? o.seat_sizes[0]));
  const [practice, setPractice] = useState<string | null>(null);
  const [rival, setRival] = useState<string | null>(null);
  const [partner, setPartner] = useState<string | null>(null);
  const [partners, setPartners] = useState<number>(2);
  const [associates, setAssociates] = useState<number>(4);
  const chosen = o.cities.find((c) => c.key === city);
  // PT-M22: a city with a financial centre beside onshore law lets the office choose one
  const [jurisdiction, setJurisdiction] = useState<string | null>(null);
  const [presence, setPresence] = useState<string | null>(null);
  const choices = chosen?.choices ?? [];
  const choice = choices.find((j) => j.key === jurisdiction) ?? choices[0];
  const [confirming, setConfirming] = useState(false);
  const body: OpenOfficeBody | null = city
    ? {
        city,
        seats: Number(seats),
        how: how as 'organic' | 'lateral_group' | 'team_lift',
        practice,
        rival_key: how === 'team_lift' ? rival : null,
        partner_id: how === 'organic' && partner ? Number(partner) : null,
        partners,
        associates,
        jurisdiction: choices.length > 1 && choice ? choice.key : null,
        presence: (presence ?? null) as OpenOfficeBody['presence'],
      }
    : null;
  const preview = useOfficePreview(slug, confirming ? body : null);
  const partnersHere = o.lawyers.filter(
    (l) => l.office_id === 0 && (l.level === 'equity partner' || l.level === 'income partner'),
  );
  return (
    <div className="tst-panel" data-testid="open-office">
      <h3 className="tst-ptitle">Open an office</h3>
      <Group align="end" wrap="wrap">
        <Select
          label="City"
          data={cities.map((c) => ({ value: c.key, label: c.label }))}
          value={city}
          onChange={(v) => {
            setCity(v);
            setJurisdiction(null);
            setPresence(null);
          }}
          data-testid="open-city"
        />
        {choices.length > 1 && (
          <Select
            label="Jurisdiction"
            data={choices.map((j) => ({ value: j.key, label: j.label }))}
            value={choice?.key ?? null}
            onChange={(v) => {
              setJurisdiction(v);
              setPresence(null);
            }}
            data-testid="open-jurisdiction"
          />
        )}
        {choice && choice.presence.length === 1 && (
          <Text size="sm" data-testid="only-presence">
            Presence: {humanize(choice.presence[0] ?? '')} (the only kind open now)
          </Text>
        )}
        {choice && choice.presence.length === 0 && (
          <Text size="sm" c="orange">
            {choice.label} lets no foreign firm open now.
          </Text>
        )}
        {choice && choice.presence.length > 1 && (
          <Select
            label="Presence"
            data={choice.presence.map((t) => ({ value: t, label: humanize(t) }))}
            value={presence ?? choice.presence[choice.presence.length - 1]}
            onChange={setPresence}
            data-testid="open-presence"
          />
        )}
        <Select
          label="How"
          data={[
            { value: 'team_lift', label: 'Team lift' },
            { value: 'lateral_group', label: 'Lateral group' },
            { value: 'organic', label: 'Organic start' },
          ]}
          value={how}
          onChange={(v) => setHow(v ?? 'team_lift')}
          data-testid="open-how"
        />
        <Select
          label="Seats"
          data={o.seat_sizes.map((s) => String(s))}
          value={seats}
          onChange={(v) => setSeats(v ?? seats)}
          data-testid="open-seats"
        />
        {how === 'organic' ? (
          <Select
            label="Partner who moves"
            data={partnersHere.map((l) => ({ value: String(l.person_id), label: l.name }))}
            value={partner}
            onChange={setPartner}
            data-testid="open-partner"
          />
        ) : (
          <>
            <Select
              label={<Glossed text="Practice" />}
              data={practices.map((p) => ({ value: p.key, label: p.label }))}
              value={practice}
              onChange={setPractice}
              data-testid="open-practice"
            />
            {how === 'team_lift' && (
              <Select
                label="From"
                data={(chosen?.rivals ?? []).map((f) => ({ value: f.key, label: f.name }))}
                value={rival}
                onChange={setRival}
                data-testid="open-rival"
              />
            )}
            <NumberInput
              label="Partners"
              min={1}
              max={10}
              value={partners}
              onChange={(v) => setPartners(Number(v))}
              w={90}
            />
            <NumberInput
              label="Associates"
              min={0}
              max={60}
              value={associates}
              onChange={(v) => setAssociates(Number(v))}
              w={100}
            />
          </>
        )}
        <Button
          disabled={city === null}
          loading={open.isPending}
          data-testid="open-submit"
          onClick={() => setConfirming(true)}
        >
          Review the lease…
        </Button>
        <ConfirmModal
          opened={confirming}
          title={`Open an office in ${chosen?.label ?? ''}`}
          confirm="Sign the lease"
          onClose={() => setConfirming(false)}
          onConfirm={() => body && open.mutate(body, { onSettled: () => setConfirming(false) })}
          pending={open.isPending}
          ready={preview.data !== undefined}
          refusal={preview.data?.refusal ?? preview.error?.message}
          testId="office-confirm"
        >
          {preview.data && !preview.data.refusal && <OfficeTerms t={preview.data} seats={seats} />}
        </ConfirmModal>
      </Group>
      {open.error && (
        <Alert color="red" mt="xs" data-testid="open-error">
          {open.error.message}
        </Alert>
      )}
    </div>
  );
}

function OfficeActions({ o, slug }: { o: Offices; slug: string }) {
  const close = useCloseOffice(slug);
  const contracts = useOfferContracts(slug);
  const [count, setCount] = useState<number>(2);
  // PT-M19c: cities whose jurisdiction trains by contract (the API says which)
  const contractCities = new Set(o.cities.filter((c) => c.training_contracts).map((c) => c.key));
  const leased = o.offices.filter((x) => x.id !== 0);
  if (leased.length === 0) return null;
  return (
    <div className="tst-panel" data-testid="office-actions">
      <h3 className="tst-ptitle">Office decisions</h3>
      <Stack gap="xs">
        {leased.map((x) => (
          <Group key={x.id} gap="sm">
            <Text w={180}>{x.label}</Text>
            {contractCities.has(x.city) && (
              <>
                <NumberInput
                  aria-label="Training contracts"
                  min={1}
                  max={30}
                  value={count}
                  onChange={(v) => setCount(Number(v))}
                  w={80}
                />
                <Button
                  size="xs"
                  variant="light"
                  loading={contracts.isPending}
                  data-testid={`offer-contracts-${x.id}`}
                  onClick={() => contracts.mutate({ officeId: x.id, count })}
                >
                  Offer training contracts
                </Button>
              </>
            )}
            <Button
              size="xs"
              color="red"
              variant="subtle"
              loading={close.isPending}
              onClick={() => close.mutate(x.id)}
            >
              Close (a one-off)
            </Button>
          </Group>
        ))}
      </Stack>
      {(contracts.error ?? close.error) && (
        <Alert color="red" mt="xs">
          {(contracts.error ?? close.error)?.message}
        </Alert>
      )}
    </div>
  );
}

function LawyersTable({ o, slug }: { o: Offices; slug: string }) {
  const seek = useSeekAdmission(slug);
  const move = useMoveLawyer(slug);
  // the lawyer whose admission and move choices are open: one row's at a time (PT-M30c fix)
  const [acting, setActing] = useState<number | null>(null);
  const officeName = new Map(o.offices.map((x) => [x.id, x.label]));
  const columns = lawyerHelper.columns([
    lawyerHelper.accessor('name', { header: 'Lawyer', sortFn: 'alphanumeric' }),
    lawyerHelper.accessor('level', {
      header: 'Level',
      cell: ({ getValue }) => <Glossed text={getValue()} prose />,
    }),
    lawyerHelper.accessor((r) => officeName.get(r.office_id) ?? '', {
      id: 'office',
      header: 'Office',
    }),
    lawyerHelper.accessor((r) => r.admissions.join(', '), { id: 'bars', header: 'Admitted' }),
    // PT-M20: a right to practise in the office that ends within the year (Brexit)
    lawyerHelper.accessor((r) => r.right_ends ?? '', {
      id: 'right_ends',
      header: 'Right ends',
      cell: ({ getValue }) =>
        getValue() ? (
          <Text size="sm" c="orange" data-testid="right-ends">
            {getValue()}
          </Text>
        ) : null,
    }),
    lawyerHelper.display({
      id: 'act',
      header: '',
      // A row's choices open on request, as native selects (PT-M30c fix): two Mantine
      // comboboxes in every row took about 3 s to mount with the 2034 save's 120-odd lawyers,
      // and two native selects in every row still rendered some 8,000 options.
      cell: ({ row }) =>
        acting !== row.original.person_id ? (
          <Button
            size="compact-xs"
            variant="subtle"
            onClick={() => setActing(row.original.person_id)}
            aria-label={`Admission or move for ${row.original.name}`}
          >
            Admission or move…
          </Button>
        ) : (
          <Group gap={4} wrap="nowrap">
            <NativeSelect
              size="xs"
              w={170}
              aria-label={`Seek an admission for ${row.original.name}`}
              data={[
                { value: '', label: 'Admission…' },
                ...(o.admission_options ?? []).map((a) => ({
                  value: `${a.route}:${a.jurisdiction}`,
                  label: a.label,
                })),
              ]}
              value=""
              onChange={(e) => {
                const v = e.currentTarget.value;
                if (!v) return;
                const [route, jurisdiction] = v.split(':');
                seek.mutate({
                  person_id: row.original.person_id,
                  jurisdiction,
                  route: route as 'exam' | 'motion' | 'register',
                });
              }}
            />
            <NativeSelect
              size="xs"
              w={130}
              aria-label={`Move ${row.original.name}`}
              data={[
                { value: '', label: 'Move to…' },
                ...o.offices.map((x) => ({ value: String(x.id), label: x.label })),
              ]}
              value=""
              onChange={(e) => {
                const v = e.currentTarget.value;
                if (v !== '')
                  move.mutate({ person_id: row.original.person_id, office_id: Number(v) });
              }}
            />
          </Group>
        ),
    }),
  ]);
  const table = useTable({
    features: gameTableFeatures,
    columns,
    data: o.lawyers,
    getRowId: (r) => String(r.person_id),
  });
  return (
    <div className="tst-panel" data-testid="lawyers-table">
      <h3 className="tst-ptitle">Lawyers and admissions</h3>
      {(seek.error ?? move.error) && (
        <Alert color="red" mb="xs">
          {(seek.error ?? move.error)?.message}
        </Alert>
      )}
      <DataTable table={table} label="Lawyers" />
    </div>
  );
}

function UkPath({ o }: { o: Offices }) {
  if (o.contracts.length === 0 && o.trainees.length === 0 && o.exams.length === 0) return null;
  return (
    <div className="tst-panel" data-testid="uk-path">
      <h3 className="tst-ptitle">Training and admissions in progress</h3>
      <Stack gap={4}>
        {o.contracts.map((c, i) => (
          <Text key={`c${i}`} size="sm">
            {c.count} training contracts offered {c.offered}: {c.filled ? 'joined' : 'join'}{' '}
            {c.starts}
          </Text>
        ))}
        {o.trainees.map((t) => (
          <Text key={t.person_id} size="sm" data-testid="trainee-row">
            {t.name}: seat in {t.seat} (seats: {t.seats.join(', ')}); qualifies {t.qualifies}
          </Text>
        ))}
        {o.exams.map((e) => (
          <Text key={`${e.person_id}-${e.jurisdiction}`} size="sm">
            {e.name}: {e.kind} in {e.jurisdiction}, result {e.result}
          </Text>
        ))}
      </Stack>
    </div>
  );
}

function Rules({ o }: { o: Offices }) {
  return (
    <SimpleGrid cols={{ base: 1, md: 2 }}>
      {o.rules.map((r) => (
        <div className="tst-panel" key={r.jurisdiction} data-testid={`rules-${r.jurisdiction}`}>
          <h3 className="tst-ptitle">{r.label}</h3>
          <Stack gap={2}>
            <Text size="sm">
              {r.market} · books in {r.currency}
            </Text>
            <Text size="sm">Regulator: {r.regulator}</Text>
            <Text size="sm">Ownership: {r.ownership}</Text>
            <Text size="sm" data-testid={`presence-${r.jurisdiction}`}>
              Foreign firms may open as: {r.presence.map(humanize).join(', ') || 'none'}
            </Text>
            {(r.options ?? [])
              .filter((x) => x.limits.length > 0)
              .map((x) => (
                <Text size="sm" key={x.type} data-testid={`limits-${r.jurisdiction}-${x.type}`}>
                  {humanize(x.type)}: {x.limits.join('; ')}
                </Text>
              ))}
            <Text size="sm">Tax on offices&apos; profit: {formatPct(r.tax_pct)}</Text>
            {r.insurance_min_cents !== null && (
              <Text size="sm">
                Indemnity insurance compulsory: at least {formatMoneyWhole(r.insurance_min_cents)} a
                claim ({formatMoneyWhole(r.insurance_llp_min_cents ?? 0)} for an LLP)
              </Text>
            )}
            {r.client_money && <Text size="sm">Client money: {r.client_money}</Text>}
            {r.llp && <Text size="sm">Firms practise as LLPs</Text>}
            {r.foreign_lawyers && (
              <Text size="sm" c="dimmed">
                {r.foreign_lawyers}
              </Text>
            )}
          </Stack>
        </div>
      ))}
    </SimpleGrid>
  );
}

export function OfficesScreen() {
  const { slug = '' } = useParams();
  const offices = useOffices(slug);
  if (offices.isError)
    return <LoadError title="The offices could not be read" error={offices.error} />;
  if (!offices.data) return <Loading />;
  const o = offices.data;
  return (
    <Stack gap="md" data-testid="offices-screen">
      <Title order={2}>Offices</Title>
      <OfficesTable o={o} />
      <OfficeActions o={o} slug={slug} />
      <OpenForm o={o} slug={slug} />
      <CitiesTable o={o} />
      <JurisdictionsPanel o={o} />
      <PresenceLimits o={o} />
      <Rules o={o} />
      <UkPath o={o} />
      <LawyersTable o={o} slug={slug} />
    </Stack>
  );
}
