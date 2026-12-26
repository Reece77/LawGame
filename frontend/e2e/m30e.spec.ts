import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M30e: the capacity levers on the Org screen (short time set and shown again after a
// reload), and one profit with the same parts on Finance and Partnership.
test('short time from the Org screen, and one profit on two screens', async ({ page }) => {
  test.setTimeout(180_000);
  const made = await page.request.post('/api/practice/pt-2008');
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, 'pt-2008');

  await page.goto('/game/pt-2008/org');
  const levers = page.getByTestId('capacity-levers');
  await expect(levers).toBeVisible({ timeout: 60_000 });
  const hours = levers.getByLabel('Hours and pay below partner, % of full time');
  await hours.fill('80');
  const saved = page.waitForResponse((r) => r.url().includes('/capacity/short-time'));
  await levers.getByTestId('short-time-save').click();
  expect((await saved).ok()).toBeTruthy();
  await page.reload();
  await expect(hours).toHaveValue('80', { timeout: 60_000 });

  await page.goto('/game/pt-2008/finance');
  const shared = page.getByTestId('profit-shared');
  await expect(shared).toBeVisible({ timeout: 60_000 });
  const figure = await shared.textContent();
  await page.goto('/game/pt-2008/partnership');
  await expect(page.getByTestId('profit-shared')).toHaveText(figure ?? '', { timeout: 60_000 });

  // full time again: later specs share this save
  await page.request.put('/api/saves/pt-2008/capacity/short-time', { data: { pct_bp: 10000 } });
});
