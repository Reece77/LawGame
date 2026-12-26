import { expect, test, type Page } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M21: Asia-Pacific. In the June 2008 practice save, the Offices screen shows each Asian
// city's presence types and their limits (a PRC representative office: no PRC-law work). Open
// a Beijing representative office (a team lifted from Jun He); in December 2008, when
// Singapore's licences open, open Singapore as a licensed firm (a team lifted from Allen &
// Gledhill). Play to mid-2010: the Beijing office's licence is granted and the PRC's rules
// refuse its PRC-law instructions, one inbox line a month.
const SAVE = 'm21-asia';

async function openOffice(page: Page, city: string, practice: RegExp, rival: string) {
  const form = page.getByTestId('open-office');
  await form.getByTestId('open-city').click();
  await page.getByRole('option', { name: city, exact: true }).click();
  await form.getByTestId('open-seats').click();
  await page.getByRole('option', { name: '10', exact: true }).click();
  await form.getByTestId('open-practice').click();
  await page.getByRole('option', { name: practice }).first().click();
  await form.getByTestId('open-rival').click();
  await page.getByRole('option', { name: rival }).click();
  await form.getByLabel('Partners').fill('2');
  await form.getByLabel('Associates').fill('4');
  await page.getByTestId('open-submit').click();
  await page.getByTestId('office-confirm-confirm').click(); // PT-M30f: its terms first
}

test('open Beijing and Singapore under their rules; PRC-law work is refused', async ({ page }) => {
  test.setTimeout(900_000);
  const made = await page.request.post(`/api/practice/pt-2008?slug=${SAVE}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, SAVE);

  await page.goto(`/game/${SAVE}/offices`);
  await expect(page.getByTestId('offices-screen')).toBeVisible({ timeout: 60_000 });
  const limits = page.getByTestId('presence-limits');
  await expect(limits.getByTestId('limits-beijing')).toContainText('no PRC-law work');
  await expect(limits.getByTestId('limits-tokyo')).toContainText('Licensed firm');
  await expect(limits.getByTestId('limits-hong_kong')).toContainText('no Hong Kong-law work');

  // Beijing: a representative office, the only presence the PRC allows a foreign firm
  await openOffice(page, 'Beijing', /Corporate/, 'Jun He');
  const beijing = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'Beijing',
  });
  await expect(beijing).toBeVisible();
  await expect(beijing).toContainText('CNY');
  await expect(beijing).toContainText('Representative office');

  // December 2008: Singapore's qualifying foreign law practice licences open
  await advanceMonths(page, SAVE, 6);
  await answerBlocking(page, SAVE);
  await page.goto(`/game/${SAVE}/offices`);
  await expect(page.getByTestId('offices-screen')).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('limits-singapore')).toContainText(
    'Singapore law only in Corporate and M&A',
  );
  await openOffice(page, 'Singapore', /Corporate/, 'A&G');
  const singapore = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'Singapore',
  });
  await expect(singapore).toBeVisible();
  await expect(singapore).toContainText('Licensed firm');
  await expect(page.getByTestId('limits-sg-licensed_firm')).toContainText('a licence');

  // to mid-2010: Beijing's licence (9 months) is granted in March 2009; from then its PRC-law
  // instructions are refused (until then every refusal is the pending licence's)
  await advanceMonths(page, SAVE, 20);
  await answerBlocking(page, SAVE);
  const inbox = await (await page.request.get(`/api/saves/${SAVE}/inbox`)).json();
  const refused = inbox.filter(
    (i: { template: string; title: string }) =>
      i.template === 'matter_refused' && i.title.includes('Beijing'),
  );
  expect(refused.length).toBeGreaterThan(0);
  expect(
    refused.some((i: { body: string }) => i.body.includes('may not practise PRC law')),
  ).toBeTruthy();
  const matters = await (await page.request.get(`/api/saves/${SAVE}/matters`)).json();
  const rows = Array.isArray(matters) ? matters : (matters.matters ?? []);
  for (const m of rows as { law?: string }[]) {
    expect(['cn', 'cn_ftz']).not.toContain(m.law ?? '');
  }
});
