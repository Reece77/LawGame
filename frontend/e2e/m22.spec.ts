import { expect, test, type Page } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M22: the Gulf. (1) In the June 2008 practice save, open Dubai in the DIFC on the Offices
// screen (the city's second jurisdiction beside onshore UAE law), lifting a litigation team
// from Al Tamimi: the office keeps its books in dirhams under a DIFC licence, and the
// Jurisdictions panel shows the DIFC Courts and onshore UAE's local advocate. Play on, a
// month at a time, until the office takes a dispute in the DIFC Courts (the seeded save's
// first, October 2009) and open it. (2) In the May 2016 practice save, open Riyadh through an
// association with a Saudi firm (the presence type, chosen on the form).

async function openForm(page: Page, slug: string) {
  await page.goto(`/game/${slug}/offices`);
  await expect(page.getByTestId('offices-screen')).toBeVisible({ timeout: 60_000 });
  return page.getByTestId('open-office');
}

async function choose(page: Page, testId: string, option: string | RegExp) {
  await page.getByTestId('open-office').getByTestId(testId).click();
  await page.getByRole('option', { name: option, exact: typeof option === 'string' }).click();
}

test('open Dubai in the DIFC and take a DIFC Courts dispute', async ({ page }) => {
  test.setTimeout(900_000);
  const slug = 'm22-difc';
  const made = await page.request.post(`/api/practice/pt-2008?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);

  const form = await openForm(page, slug);
  await choose(page, 'open-city', 'Dubai');
  await choose(page, 'open-jurisdiction', 'DIFC');
  await choose(page, 'open-how', 'Team lift');
  await choose(page, 'open-seats', '10');
  await choose(page, 'open-practice', /Commercial litigation/);
  await choose(page, 'open-rival', 'Al Tamimi');
  await form.getByLabel('Partners').fill('2');
  await form.getByLabel('Associates').fill('3');
  await page.getByTestId('open-submit').click();
  await page.getByTestId('office-confirm-confirm').click(); // PT-M30f: its terms first
  const dubai = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'Dubai',
  });
  await expect(dubai).toBeVisible();
  await expect(dubai).toContainText('DIFC');
  await expect(dubai).toContainText('AED');
  await expect(dubai).toContainText('Licensed firm');
  const choices = page.getByTestId('choices-dubai');
  await expect(choices.getByTestId('choice-ae_difc')).toContainText('DIFC Courts');
  await expect(choices.getByTestId('choice-ae')).toContainText('local advocate');
  await expect(page.getByTestId('rules-ae_difc')).toBeVisible(); // the bar it chose

  // a month at a time until a case in the DIFC Courts arrives (each new case's page says its
  // court; the seeded save's first is in October 2009, 16 months on)
  const seen = new Set<number>();
  let found: number | null = null;
  for (let month = 0; month < 30 && found === null; month += 1) {
    await advanceMonths(page, slug, 1);
    const rows = await (await page.request.get(`/api/saves/${slug}/matters`)).json();
    for (const row of rows as { id: number; kind: string }[]) {
      if (row.kind !== 'case' || seen.has(row.id)) continue;
      seen.add(row.id);
      const m = await (await page.request.get(`/api/saves/${slug}/matters/${row.id}`)).json();
      if (m.court === 'DIFC Courts') {
        found = row.id;
        break;
      }
    }
  }
  expect(found, 'a case in the DIFC Courts within 30 months').not.toBeNull();
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/matters/${found}`);
  await expect(page.getByText('DIFC Courts').first()).toBeVisible({ timeout: 60_000 });
});

test('open Riyadh through an association', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm22-riyadh';
  const made = await page.request.post(`/api/practice/pt-2016?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);

  const form = await openForm(page, slug);
  await expect(page.getByTestId('choices-riyadh')).toContainText('Association, Joint venture');
  await expect(page.getByTestId('choices-riyadh')).toContainText('Saudi courts');
  await choose(page, 'open-city', 'Riyadh');
  await expect(form.getByTestId('open-jurisdiction')).toHaveCount(0); // one jurisdiction
  await choose(page, 'open-presence', 'Association');
  await choose(page, 'open-how', 'Team lift');
  await choose(page, 'open-seats', '5');
  await choose(page, 'open-practice', /Banking/);
  await choose(page, 'open-rival', 'Zamakhchary');
  await form.getByLabel('Partners').fill('1');
  await form.getByLabel('Associates').fill('2');
  await page.getByTestId('open-submit').click();
  await page.getByTestId('office-confirm-confirm').click(); // PT-M30f: its terms first
  const riyadh = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'Riyadh',
  });
  await expect(riyadh).toBeVisible();
  await expect(riyadh).toContainText('Association');
  await expect(riyadh).toContainText('SAR');
  await expect(riyadh).toContainText('Saudi Arabia');
});
