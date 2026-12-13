import { expect, test } from '@playwright/test';
import { answerDialog, continueMonth } from './helpers.js';

// PT-M29 sub-task 6 (read for the New York start: the London 2010 start is a follow-up, the
// brief's decision 3): found the New York 2010 boutique under a challenge with the tutorial on,
// finish the tutorial's first step, and see the challenge on the Rankings screen.
test('start in 2010 under a challenge, finish the tutorial first step', async ({ page }) => {
  test.setTimeout(180_000); // a 2010 start plays the world's first five years unseen
  await page.goto('/new');
  await page.getByLabel('Firm name').fill('Brink LLP');
  await page.getByTestId('scenario').click();
  await page.getByRole('option', { name: 'New York, 2010' }).click();
  await page.getByText('Challenge', { exact: true }).click();
  await page.getByTestId('challenge').click();
  await page.getByRole('option', { name: 'Back from the brink' }).click();
  await expect(page.getByTestId('challenge-detail')).toContainText(
    'Place in the top 200 of the revenue table for fiscal 2015',
  );
  await page.getByTestId('tutorial').check();
  const created = page.waitForResponse(
    (r) => r.request().method() === 'POST' && r.url().endsWith('/api/saves'),
    { timeout: 120_000 },
  );
  await page.getByRole('button', { name: 'Found the firm' }).click();
  expect((await created).ok()).toBe(true);
  await expect(page.getByTestId('date')).toHaveText('Jan 2010');
  await expect(page.getByTestId('challenge-badge')).toHaveText('Back from the brink');

  const coach = page.getByTestId('tutorial-coach');
  await expect(coach.getByTestId('tutorial-step')).toHaveText('Your first month');
  await expect(coach.getByTestId('tutorial-progress')).toHaveText('0 of 6');
  await continueMonth(page);
  await expect(page.getByTestId('date')).toHaveText('Feb 2010');
  await expect(coach.getByTestId('tutorial-progress')).toHaveText('1 of 6');
  await expect(coach.getByTestId('tutorial-step')).not.toHaveText('Your first month');
  await coach.getByTestId('tutorial-go').click();
  await expect(page).toHaveURL(/\/game\/brink-llp\/(recruitment|matters)$/);

  await answerDialog(page);
  await page.getByRole('link', { name: 'Rankings' }).click();
  await page.getByTestId('tab-challenges').click();
  await expect(page.getByTestId('this-challenge')).toContainText('Back from the brink');
  await expect(page.getByTestId('this-challenge')).toContainText('Judged by April 2016');

  await coach.getByTestId('tutorial-skip').click();
  await expect(coach).toBeHidden();
});
