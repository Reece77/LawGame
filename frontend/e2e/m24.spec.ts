import { expect, test } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M24: outside capital. (1) In the May 2016 `pt-london` practice save (a London office
// lifted from Clifford Chance), the Capital screen offers an England and Wales ABS for the
// London office and refuses New York's routes with the rule's reason; propose it, and the
// partners' vote opens and is counted at the month's end. (2) In the November 2017
// `pt-capital` practice save (London already an ABS, with a private-equity offer on the desk),
// put the offer to the partners, canvass them (PT-M4's lobbying, as m13 does), and the next
// month the investor holds its stake in the London ABS, shown on the cap table.

test('convert the London office to an ABS', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm24-london';
  const made = await page.request.post(`/api/practice/pt-london?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/capital`);
  await expect(page.getByRole('heading', { name: 'Capital', exact: true })).toBeVisible({
    timeout: 60_000,
  });
  await expect(page.getByTestId('refused-company-us_ny')).toContainText('forbid');
  const proposed = page.waitForResponse(
    (r) => r.url().endsWith('/capital/convert') && r.request().method() === 'POST',
  );
  await page.getByTestId('convert-abs-ew').click();
  expect((await proposed).ok()).toBeTruthy();
  await advanceMonths(page, slug, 1);
  await answerBlocking(page, slug);
  const pship = await (await page.request.get(`/api/saves/${slug}/partnership`)).json();
  const votes = pship.votes as { title: string; status: string }[];
  expect(votes.some((v) => v.title.includes('convert to an ABS'))).toBeTruthy();
});

test('take a private-equity stake in the London ABS', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm24-pe';
  const made = await page.request.post(`/api/practice/pt-capital?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/capital`);
  await expect(page.getByRole('heading', { name: 'Capital', exact: true })).toBeVisible({
    timeout: 60_000,
  });
  await expect(page.getByTestId('entity-status-1')).toHaveText('Active');
  await expect(page.getByTestId('listed-firm-row').first()).toBeVisible(); // the history
  const offer = page.getByTestId('offer-row').first();
  await expect(offer).toContainText('A stake');
  await offer.getByRole('button', { name: 'Put to the partners' }).click();
  await expect(page.getByTestId('offer-row')).toHaveCount(1);
  const pship = await (await page.request.get(`/api/saves/${slug}/partnership`)).json();
  type P = { person_id: number; klass: string; is_you: boolean };
  for (const p of (pship.partners as P[]).filter((x) => x.klass === 'equity' && !x.is_you)) {
    const lobbied = await page.request.post(`/api/saves/${slug}/partnership/lobby`, {
      data: { person_id: p.person_id },
    });
    expect(lobbied.ok()).toBeTruthy();
  }
  for (let month = 0; month < 3; month += 1) {
    await advanceMonths(page, slug, 1);
    await answerBlocking(page, slug);
    const body = await (await page.request.get(`/api/saves/${slug}/capital`)).json();
    if (body.investors.length > 0) break;
  }
  await page.reload();
  await expect(page.getByTestId('investor-row')).toHaveCount(1);
  await expect(page.getByTestId('holder-row').filter({ hasText: 'Investor' })).toHaveCount(1);
  await expect(page.getByTestId('entity-outside-1')).not.toHaveText('0.00%');
});
