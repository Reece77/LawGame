import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M30a: case merit, settlement and trial weeks. In the June 2016 `pt-cases` practice save
// two commercial cases are open: the other side has offered to settle the first, and the second
// is listed for trial this month. On the first's Matter screen the Case view shows the side, the
// stage and the offer; accept it and the matter closes settled. Then open the second's Trial
// screen and play its five steps (a granted motion may end it sooner) to a verdict.

type Row = { id: number; kind: string };

test('settle one case and take another to a verdict', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm30a-cases';
  const made = await page.request.post(`/api/practice/pt-cases?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);

  const trials = await (await page.request.get(`/api/saves/${slug}/trials`)).json();
  const listed = trials.find((t: { status: string }) => t.status === 'listed');
  expect(listed).toBeTruthy();
  const rows: Row[] = await (await page.request.get(`/api/saves/${slug}/matters`)).json();
  let offered: number | null = null;
  for (const r of rows.filter((x) => x.kind === 'case' && x.id !== listed.matter_id)) {
    const m = await (await page.request.get(`/api/saves/${slug}/matters/${r.id}`)).json();
    if (m.case && m.settlement) {
      offered = r.id;
      break;
    }
  }
  expect(offered).not.toBeNull();

  // settle the first: the Case view shows the offer; the client takes the firm's advice
  await page.goto(`/game/${slug}/matters/${offered}`);
  const view = page.getByTestId('case-view');
  await expect(view).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('case-range')).toContainText('For the');
  await expect(page.getByTestId('case-offer').first()).toContainText('The other side');
  await expect(page.getByTestId('case-counter')).toBeVisible();
  await page.getByTestId('settlement').getByRole('button', { name: 'Accept' }).click();
  await expect(page.getByTestId('matter-status')).toHaveText('Settled');
  await expect(page.getByTestId('case-offer').first()).toContainText('Accepted');

  // take the second to a verdict, step by step
  await page.goto(`/game/${slug}/trials/${listed.matter_id}`);
  await expect(page.getByTestId('trial-steps')).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('trial-step')).toHaveCount(5);
  for (let i = 0; i < 5; i += 1) {
    if (await page.getByTestId('trial-verdict').isVisible()) break;
    const played = page.getByText('to come');
    const before = await played.count();
    await page.getByRole('button', { name: 'Play it steady' }).click();
    await expect(played).toHaveCount(before - 1);
  }
  const verdict = page.getByTestId('trial-verdict');
  await expect(verdict).toBeVisible();
  await expect(verdict).toContainText(/The case was (won|lost)/);
  await expect(page.getByTestId('trial-actions')).toHaveCount(0);
  const after = await (
    await page.request.get(`/api/saves/${slug}/trials/${listed.matter_id}`)
  ).json();
  expect(['won', 'lost']).toContain(after.result);
  const matter = await (
    await page.request.get(`/api/saves/${slug}/matters/${listed.matter_id}`)
  ).json();
  expect(matter.status).toBe('closed');
});
