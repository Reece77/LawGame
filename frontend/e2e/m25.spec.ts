import { expect, test } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M25 (sub-task 6): in its own copy of the 2016 practice save, open an own centre in Belfast
// from the Market screen's competitors panel, then outsource an open matter's document review
// to an ALSP from the Matter screen, and bring it back.
const SAVE = 'm25-centre';

test('open an own centre and outsource a review to an ALSP', async ({ page }) => {
  test.setTimeout(300_000);
  const made = await page.request.post(`/api/practice/pt-2016?slug=${SAVE}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, SAVE);

  await page.goto(`/game/${SAVE}/market`);
  const panel = page.getByTestId('competitors');
  await expect(panel).toBeVisible({ timeout: 60_000 });
  await expect(panel.getByTestId('arm-row')).toHaveCount(4);
  await expect(panel.getByTestId('alsp-share')).toContainText('%');
  if (!(await panel.getByTestId('centre').isVisible())) {
    await panel.getByTestId('centre-city').click();
    await page.getByRole('option', { name: /Belfast/ }).click();
    await panel.getByTestId('open-centre').click();
  }
  await expect(panel.getByTestId('centre')).toContainText('Belfast');

  const matters = (await (await page.request.get(`/api/saves/${SAVE}/matters`)).json()) as {
    id: number;
    practice: string;
    status: string;
  }[];
  const open = matters.filter((m) => m.status === 'open');
  const pick = open.find((m) => m.practice === 'commercial_litigation') ?? open[0];
  expect(pick).toBeTruthy();
  await page.goto(`/game/${SAVE}/matters/${pick.id}`);
  const out = page.getByTestId('outsourcing');
  await expect(out).toBeVisible({ timeout: 60_000 });
  if (await out.getByTestId('outsourced-to').isVisible()) {
    await out.getByRole('button', { name: 'Bring it back' }).click();
  }
  await out.getByTestId('outsource-provider').click();
  await page.getByRole('option', { name: /Epiq/ }).click();
  await out.getByTestId('outsource').click();
  await expect(out.getByTestId('outsourced-to')).toContainText('Epiq');
  await expect(out.getByTestId('outsource-error')).toHaveCount(0);
  await out.getByRole('button', { name: 'Bring it back' }).click();
  await expect(out.getByTestId('outsource-provider')).toBeVisible();
});
