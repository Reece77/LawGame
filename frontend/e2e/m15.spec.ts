import { expect, test } from '@playwright/test';
import { advanceMonths } from './helpers.js';

// PT-M15: in the risk practice save (June 2008), a claim from an escaped error has been through
// notice, investigation and defence to the claimant's offer: settle it on the Risk screen and
// see the policy pay its part. The month's reconciliation found a client-account shortfall:
// the next month raises the critical event, and a second claim surfaces.
test('a claim settles under the policy and a trust shortfall raises a critical event', async ({
  page,
}) => {
  test.setTimeout(300_000);
  const made = await page.request.post('/api/practice/pt-risk');
  expect([200, 409]).toContain(made.status());

  await page.goto('/game/pt-risk/risk');
  await expect(page.getByRole('heading', { name: 'Risk' })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('policy')).toContainText('premium');
  // PT-M30e: the save's firm has run two years, so it may have claims of its own as well; the
  // staged one is the only one with an offer to settle
  await expect(page.getByTestId('claim-row').first()).toBeVisible();
  const claims = await page.getByTestId('claim-row').count();
  const settle = page.locator('[data-testid^="settle-claim-"]');
  await expect(settle).toBeVisible();
  const claim = ((await settle.getAttribute('data-testid')) ?? '').replace('settle-claim-', '');
  await settle.click();
  await expect(page.getByTestId(`claim-stage-${claim}`)).toContainText('Settled');
  await expect(page.getByTestId(`claim-paid-${claim}`)).toContainText('/');
  await expect(page.getByTestId('trust')).toContainText('made good');

  await advanceMonths(page, 'pt-risk', 1);
  const game = await (await page.request.get('/api/saves/pt-risk/game')).json();
  expect(game.blocking_event_id).not.toBeNull();
  await page.goto('/game/pt-risk');
  await expect(page.getByRole('dialog')).toContainText('A shortfall in the client account', {
    timeout: 60_000,
  });
  await page.getByRole('dialog').getByRole('button', { name: 'Choose A' }).click();

  await page.goto('/game/pt-risk/risk');
  await expect(page.getByTestId('claim-row')).toHaveCount(claims + 1);
});
