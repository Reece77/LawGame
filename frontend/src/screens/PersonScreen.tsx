import { Badge, Group, SimpleGrid, Stack, Table, Text, Title } from '@mantine/core';
import { Link, useParams } from 'react-router';
import { AttributeRange } from '../core/components/AttributeRange';
import { PersonOrgPanel } from '../components/PersonOrgPanel';
import { rangeText } from '../core/lib/attr';
import { StrainBar } from '../components/StrainBar';
import { usePerson, type PersonProfile } from '../lib/api';
import { Loading, LoadError } from '../core/components/ScreenState';
import { formatHours, formatMoneyWhole, humanize } from '../core/lib/format';
import { Glossed, Term } from '../components/Term';

// The Person profile (spec 16): skills and personality as revealed ranges, the practice
// familiarity grid, potential as a phrase, and strain for the player's own people.
const GROUPS: { key: string; label: string }[] = [
  { key: 'legal', label: 'Legal craft' },
  { key: 'client', label: 'Client' },
  { key: 'working', label: 'Working' },
  { key: 'leadership', label: 'Leadership' },
  { key: 'business_services', label: 'Business services' },
];

function Panel({ title, children }: { title: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="tst-panel">
      <h3 className="tst-ptitle">{typeof title === 'string' ? <Glossed text={title} /> : title}</h3>
      {children}
    </div>
  );
}

function Rows({ items }: { items: PersonProfile['skills'] }) {
  return (
    <>
      {items.map((s) => (
        <div className="tst-row" key={s.key}>
          <span>{s.label}</span>
          <AttributeRange range={s} label={s.label} />
        </div>
      ))}
    </>
  );
}

export function PersonScreen() {
  const { slug = '', personId = '' } = useParams();
  const person = usePerson(slug, Number(personId));
  if (person.isError)
    return <LoadError title="The person could not be read" error={person.error} />;
  if (!person.data) return <Loading />;
  const p = person.data;
  return (
    <Stack gap="md">
      <Group justify="space-between" align="flex-end">
        <div>
          <Text size="sm">
            <Link to={`/game/${slug}/people`}>People</Link>
          </Text>
          <Title order={2} data-testid="person-name">
            {p.name}
          </Title>
          <Text c="dimmed">
            <Glossed text={humanize(p.level)} prose /> · {p.role_label} · age {p.age}
            {p.school_tier ? ` · ${p.school_tier} law school` : ''}
          </Text>
        </div>
        <Group gap="xs">
          {p.is_founder && <Badge variant="light">You</Badge>}
          {p.founding_partner && <Badge variant="outline">Founding partner</Badge>}
        </Group>
      </Group>

      <SimpleGrid cols={{ base: 1, md: 3 }}>
        <Panel title="Summary">
          <div className="tst-row">
            <span>
              <Glossed text="Ability" />
            </span>
            <span className="tst-num">{rangeText(p.ability)}</span>
          </div>
          <div className="tst-row">
            <span>
              <Glossed text="Potential" />
            </span>
            <span data-testid="potential">{p.potential}</span>
          </div>
          <div className="tst-row">
            <span>
              <Glossed text="Bar admissions" />
            </span>
            <span>{p.bar_admissions.length ? p.bar_admissions.join(', ') : '—'}</span>
          </div>
          {p.office && (
            <div className="tst-row">
              <span>Office</span>
              <span data-testid="person-office">{p.office}</span>
            </div>
          )}
          {(p.admissions ?? []).map((a) => (
            <div className="tst-row" key={`${a.jurisdiction}-${a.how}`} data-testid="admission-row">
              <span>{a.jurisdiction}</span>
              <span>
                {humanize(a.how)}
                {a.since ? ` · ${a.since}` : ''}
              </span>
            </div>
          ))}
          {p.background && (
            <div className="tst-row">
              <span>Background</span>
              <span>{p.background}</span>
            </div>
          )}
          {p.book_cents != null && (
            <div className="tst-row">
              <span>
                <Glossed text="Book of business" />
              </span>
              <span className="tst-num">{formatMoneyWhole(p.book_cents)} a year</span>
            </div>
          )}
          <div className="tst-row">
            <span>Capacity / target</span>
            <span className="tst-num">
              {formatHours(p.capacity_hours)} / {formatHours(p.billable_target_hours)}
            </span>
          </div>
          {p.strain != null && (
            <div className="tst-row">
              <span>
                <Glossed text="Strain" />
              </span>
              <StrainBar strain={p.strain} burntOut={p.burnt_out ?? false} />
            </div>
          )}
          <div className="tst-row">
            <span>Interests</span>
            <span>{p.interests ? p.interests.map(humanize).join(', ') : 'Unknown'}</span>
          </div>
          <div className="tst-row">
            <span>Work style</span>
            <span>{p.work_style ? humanize(p.work_style) : 'Unknown'}</span>
          </div>
          {p.tags.length > 0 && (
            <div className="tst-row">
              <span>Traits</span>
              <span>{p.tags.map((t) => t.label).join(', ')}</span>
            </div>
          )}
        </Panel>

        <Panel title={<Term id="familiarity">Practice familiarity</Term>}>
          <Table data-testid="familiarity-grid">
            <Table.Tbody>
              {p.familiarity.map((f) => (
                <Table.Tr key={f.practice}>
                  <Table.Td>{f.label}</Table.Td>
                  <Table.Td ta="right">
                    <AttributeRange range={f} label={f.label} />
                  </Table.Td>
                </Table.Tr>
              ))}
            </Table.Tbody>
          </Table>
        </Panel>

        <Panel title="Personality">
          <Rows items={p.personality} />
        </Panel>
      </SimpleGrid>

      {p.own_firm && <PersonOrgPanel slug={slug} personId={p.id} />}

      <SimpleGrid cols={{ base: 1, md: 3 }} data-testid="skills">
        {GROUPS.map((g) => (
          <Panel key={g.key} title={g.label}>
            <Rows items={p.skills.filter((s) => s.group === g.key)} />
          </Panel>
        ))}
      </SimpleGrid>
    </Stack>
  );
}
