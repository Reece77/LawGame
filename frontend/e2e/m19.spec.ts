import { expect, test } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M19: the world framework. In the May 2016 practice save, open a London office on the
// Offices screen (a team lifted from Clifford Chance): it is England and Wales on the frame,
// keeps its books in sterling and is a full practice. Play through the referendum to the end
// of October 2016: sterling's fall (H.10: $1.4524 in May, $1.2330 in October) shows on the
// Finance screen's FX line, the London office's prices fall in dollars and the translation
// reserve turns negative, so the firm's US-dollar PEP takes London's profit at the lower rate.
const SAVE = 'm19-sterling';

test('open London before the referendum and watch sterling move the dollar books', async ({
  page,
}) => {
  test.setTimeout(600_000);
  const made = await page.request.post(`/api/practice/pt-2016?slug=${SAVE}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, SAVE);

  await page.goto(`/game/${SAVE}/offices`);
  await expect(page.getByTestId('offices-screen')).toBeVisible({ timeout: 60_000 });
  const form = page.getByTestId('open-office');
  await form.getByTestId('open-city').click();
  await page.getByRole('option', { name: 'London' }).click();
  await form.getByTestId('open-seats').click();
  await page.getByRole('option', { name: '10', exact: true }).click();
  await form.getByTestId('open-practice').click();
  await page
    .getByRole('option', { name: /Corporate/ })
    .first()
    .click();
  await form.getByTestId('open-rival').click();
  await page.getByRole('option', { name: 'Clifford Chance' }).click();
  await form.getByLabel('Partners').fill('2');
  await form.getByLabel('Associates').fill('4');
  await page.getByTestId('open-submit').click();
  await page.getByTestId('office-confirm-confirm').click(); // PT-M30f: its terms first
  const london = page.getByTestId('offices-table').getByTestId('office-row').filter({
    hasText: 'London',
  });
  await expect(london).toBeVisible();
  await expect(london).toContainText('GBP');
  await expect(london).toContainText('Full practice');
  await expect(page.getByTestId('presence-ew')).toContainText('Full practice');

  // May to October 2016: the referendum in June, sterling's fall to October
  await advanceMonths(page, SAVE, 6);
  await answerBlocking(page, SAVE);
  await page.goto(`/game/${SAVE}/finance`);
  const fx = page.getByTestId('fx-line');
  await expect(fx).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('fx-rate-GBP')).toContainText('$1.2330 per GBP');
  await expect(page.getByTestId('fx-rate-GBP')).toContainText('-');
  await expect(page.getByTestId('fx-reserve')).toBeVisible();

  const finance = await (await page.request.get(`/api/saves/${SAVE}/finance`)).json();
  expect(finance.fx.rates[0].change_pct).toBeLessThan(-10);
  expect(finance.fx.reserve_cents).toBeLessThan(0);
  const offices = await (await page.request.get(`/api/saves/${SAVE}/offices`)).json();
  const city = offices.cities.find((c: { key: string }) => c.key === 'london');
  expect(city.fx_index_pct).toBeLessThan(70); // $1.2330 over 2005's $1.82
});
