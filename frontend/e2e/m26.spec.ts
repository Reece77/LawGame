import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M26: litigation finance. In the June 2016 `pt-funding` practice save (plaintiff class
// actions opened in May, most on contingency and none funded), the Finance screen's funding
// panel shows what the US rules allow; ask funders for a portfolio deal, sign the offer, and
// the deal is shown with its cases and advances. Then open a facility against receivables and
// WIP and draw an advance: the drawn amount, the base and what it pledges are shown, and the
// exposure includes it.

test('take a portfolio deal and draw an advance against receivables', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm26-funding';
  const made = await page.request.post(`/api/practice/pt-funding?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/finance`);
  const panel = page.getByTestId('funding-panel');
  await expect(panel).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('funding-rules')).toContainText('Allowed');

  const portfolios = page.getByTestId('portfolios');
  await portfolios
    .getByRole('button', { name: /Ask funders/ })
    .first()
    .click();
  const offer = page.getByTestId('portfolio-offer').first();
  await expect(offer).toContainText('offers to fund');
  await offer.getByRole('button', { name: 'Sign' }).click();
  await expect(page.getByTestId('portfolio-deals')).toBeVisible();
  await expect(page.getByTestId('portfolio-offer')).toHaveCount(0);

  const facility = page.getByTestId('facility');
  await facility.getByRole('button', { name: 'Open a facility' }).click();
  await expect(page.getByTestId('facility-terms')).toContainText('of receivables');
  const funding = await (await page.request.get(`/api/saves/${slug}/finance/funding`)).json();
  const room = funding.facility.available_cents as number;
  expect(room).toBeGreaterThan(0);
  const dollars = Math.max(1, Math.floor(room / 200)); // half of what the base allows
  await facility.getByLabel('Amount (dollars)').fill(String(dollars));
  await facility.getByRole('button', { name: 'Draw' }).click();
  await expect(page.getByTestId('facility-drawn')).not.toContainText('Drawn $0 ');
  const after = await (await page.request.get(`/api/saves/${slug}/finance/funding`)).json();
  expect(after.facility.drawn_cents).toBe(dollars * 100);
  expect(after.exposure_cents).toBeGreaterThanOrEqual(dollars * 100);
});
