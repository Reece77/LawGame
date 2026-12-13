import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M30 (sub-task 6): in its own copy of the 2008 practice save, second an associate to a
// client from the Alumni screen, then see an alum refer work: the test-only route has the
// first alum who can send work do so through the engine's own call (a referral at the
// engine's monthly odds could take years), and the referral shows on the Alumni screen and in
// the inbox, linked back to the Alumni screen.
const SAVE = 'm30-alumni';

test('second an associate to a client and see an alum refer work', async ({ page }) => {
  test.setTimeout(300_000);
  const made = await page.request.post(`/api/practice/pt-2008?slug=${SAVE}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, SAVE);

  await page.goto(`/game/${SAVE}/alumni`);
  await expect(page.getByRole('heading', { name: 'Alumni', exact: true })).toBeVisible({
    timeout: 60_000,
  });
  await expect(page.getByTestId('alum-row').first()).toBeVisible();

  // Second an associate to a client for six months.
  const sec = page.getByTestId('secondments');
  if ((await sec.getByTestId('secondment-row').count()) === 0) {
    await sec.getByTestId('second-person').click();
    await page.getByRole('option').first().click();
    await sec.getByTestId('second-client').click();
    await page.getByRole('option').first().click();
    await sec.getByTestId('second-months').fill('6');
    await sec.getByTestId('second-submit').click();
  }
  await expect(sec.getByTestId('second-error')).toHaveCount(0);
  await expect(sec.getByTestId('secondment-row')).toHaveCount(1);
  await expect(sec.getByTestId('secondment-row').first()).toContainText('out');

  // An alum refers work.
  const refer = await page.request.post(`/api/saves/${SAVE}/debug/alum-refers`);
  expect(refer.status()).toBe(200);
  await page.reload();
  await expect(page.getByTestId('referral-row').first()).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('referral-total')).not.toHaveText('0');

  await page.goto(`/game/${SAVE}/inbox`);
  const item = page.getByText(/opens .* at |sends work from /).first();
  await expect(item).toBeVisible({ timeout: 60_000 });
});
