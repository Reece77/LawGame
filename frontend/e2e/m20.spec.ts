import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M20: Europe. Two parts, the brief's two steps.
//
// 1. Open Brussels under the EU institutions: from the June 2008 practice save, on the Offices
//    screen, a team lifted from Stibbe in competition. The office keeps euro books, its lawyers
//    are admitted at the EU-law bar and its rules panel is the EU institutions'.
// 2. Staff an EU merger filing with EU-qualified lawyers: the `pt-brussels` practice save is the
//    same firm with that Brussels office and an EU merger clearance open there for one of
//    Brussels's clients. The filing is made in the save's setup through the engine's own
//    calls (OpenOffice, then intake's `new_matter` and `open_checked`), not by normal play: no
//    seed reaches a Brussels competition matter by 2015 (PT-M20 decision 8, a frame defect
//    owned by PT-M23). This tests the path, not the market. The second Brussels partner joins
//    the team; a New York partner may join it but not lead it (the EU-law rule).

test('open Brussels under the EU institutions', async ({ page }) => {
  test.setTimeout(300_000);
  const slug = 'm20-open';
  const made = await page.request.post(`/api/practice/pt-2008?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);

  await page.goto(`/game/${slug}/offices`);
  await expect(page.getByTestId('offices-screen')).toBeVisible({ timeout: 60_000 });
  const form = page.getByTestId('open-office');
  await form.getByTestId('open-city').click();
  await page.getByRole('option', { name: 'Brussels' }).click();
  await form.getByTestId('open-jurisdiction').click();
  await page.getByRole('option', { name: /EU institutions/ }).click();
  await form.getByTestId('open-seats').click();
  await page.getByRole('option', { name: '10', exact: true }).click();
  await form.getByTestId('open-practice').click();
  await page
    .getByRole('option', { name: /Antitrust/ })
    .first()
    .click();
  await form.getByTestId('open-rival').click();
  await page.getByRole('option', { name: 'Stibbe' }).click();
  await form.getByLabel('Partners').fill('1');
  await form.getByLabel('Associates').fill('2');
  await page.getByTestId('open-submit').click();
  await page.getByTestId('office-confirm-confirm').click(); // PT-M30f: its terms first

  const brussels = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'Brussels',
  });
  await expect(brussels).toBeVisible();
  await expect(brussels).toContainText('EUR');
  await expect(page.getByTestId('rules-eu')).toBeVisible();
  const offices = await (await page.request.get(`/api/saves/${slug}/offices`)).json();
  const office = offices.offices.find((o: { city: string }) => o.city === 'brussels');
  expect(office.jurisdiction).toBe('eu');
  const there = offices.lawyers.filter((l: { office_id: number }) => l.office_id === office.id);
  expect(there.length).toBe(3);
  for (const l of there) expect(l.admissions.join(' ')).toContain('EU law');
});

test('staff an EU merger filing with EU-qualified lawyers', async ({ page }) => {
  test.setTimeout(300_000);
  const slug = 'm20-filing';
  const made = await page.request.post(`/api/practice/pt-brussels?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);

  const matters = await (await page.request.get(`/api/saves/${slug}/matters`)).json();
  const filing = matters.find(
    (m: { office: string; kind_label: string }) =>
      m.office === 'Brussels' && m.kind_label === 'Merger clearance',
  );
  expect(filing).toBeTruthy();
  const offices = await (await page.request.get(`/api/saves/${slug}/offices`)).json();
  const office = offices.offices.find((o: { city: string }) => o.city === 'brussels');
  const inBrussels = offices.lawyers.filter(
    (l: { office_id: number }) => l.office_id === office.id,
  );
  const detail = await (await page.request.get(`/api/saves/${slug}/matters/${filing.id}`)).json();
  const onTeam = new Set(detail.team.map((t: { person: { id: number } }) => t.person.id));
  const partner = inBrussels.find(
    (l: { person_id: number; level: string }) =>
      l.level === 'equity partner' && !onTeam.has(l.person_id),
  );
  expect(partner).toBeTruthy();
  const newYorkers = offices.lawyers.filter(
    (l: { office_id: number; level: string; person_id: number }) =>
      l.office_id === 0 && l.level === 'equity partner' && !onTeam.has(l.person_id),
  );

  await page.goto(`/game/${slug}/matters/${filing.id}`);
  await expect(page.getByTestId('matter-office')).toContainText('Brussels');
  const board = page.getByTestId('staffing-board');
  await expect(board).toBeVisible({ timeout: 60_000 });
  await page.waitForLoadState('networkidle');

  // the second Brussels partner joins the filing's team
  const card = board.locator(`[data-testid="board-person"][data-person="${partner.name}"]`);
  await board.getByLabel('Hours a month', { exact: true }).fill('20');
  await card.dragTo(board.getByTestId('team-drop'), { targetPosition: { x: 40, y: 12 } });
  const member = board.locator(`[data-testid="team-member"][data-person="${partner.name}"]`);
  await expect(member).toBeVisible();
  for (const t of (await (await page.request.get(`/api/saves/${slug}/matters/${filing.id}`)).json())
    .team) {
    const who = offices.lawyers.find((l: { person_id: number }) => l.person_id === t.person.id);
    expect(who.admissions.join(' ')).toContain('EU law');
  }

  // a New York partner may help, but may not lead EU work
  // (PT-M30e: the first with ten free hours; the settled firm's partners are busy)
  let newYork: { person_id: number; name: string } | undefined;
  for (const l of newYorkers) {
    const added = await page.request.post(`/api/saves/${slug}/matters/${filing.id}/team`, {
      data: { person_id: l.person_id, hours: 10 },
    });
    if (added.ok()) {
      newYork = l;
      break;
    }
    expect((await added.json()).code).toBe('over_capacity');
  }
  if (newYork === undefined) throw new Error('no New York partner has ten free hours');
  await page.reload();
  const ny = board.locator(`[data-testid="team-member"][data-person="${newYork.name}"]`);
  await expect(ny).toBeVisible({ timeout: 60_000 });
  await ny.getByRole('button', { name: 'Make lead' }).click();
  await expect(page.getByTestId('matter-error')).toContainText('not admitted');
});
