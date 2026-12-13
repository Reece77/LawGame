import { expect, test, type Page } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M28: conversations, without an LLM (the moves are picked from the buttons). On a copy of
// the practice save (a 60-lawyer firm in June 2008): pitch an open RFP and hold its pitch
// meeting, then play on to December and hold an equity partner's pay talk.

type Talks = { available: { kind: string; subject_id: number; label: string }[] };

async function talks(page: Page, slug: string): Promise<Talks> {
  return (await page.request.get(`/api/saves/${slug}/talks`)).json();
}

// pitch the first open RFP not yet pitched with the managing partner (through the API: the
// Market screen's pitch is PT-M5's own smoke test); true once a pitch meeting can be held
async function pitchOne(page: Page, slug: string): Promise<boolean> {
  const market = await (await page.request.get(`/api/saves/${slug}/market`)).json();
  const rfp = (market.rfps as { id: number; status: string; pitched: boolean }[]).find(
    (r) => r.status === 'open' && !r.pitched,
  );
  if (rfp === undefined) return false;
  const firm = await (await page.request.get(`/api/saves/${slug}/partnership`)).json();
  const mp = (firm.partners as { person_id: number; is_mp: boolean }[]).find((p) => p.is_mp);
  expect(mp).toBeDefined();
  const made = await page.request.post(`/api/saves/${slug}/rfps/${rfp.id}/pitch`, {
    data: { team: [mp?.person_id] },
  });
  expect(made.ok()).toBeTruthy();
  return (await talks(page, slug)).available.some((t) => t.kind === 'pitch');
}

// open the conversation, answer every prompt with the same moves and finish it
async function hold(page: Page, slug: string, label: string, moves: string[]): Promise<void> {
  await page.goto(`/game/${slug}/conversations`);
  await page
    .getByTestId('talk-row')
    .filter({ hasText: label })
    .first()
    .getByTestId('open-talk')
    .click();
  const talk = page.getByTestId('conversation');
  await expect(talk.getByTestId('talk-facts')).toBeVisible();
  const prompts = await talk.getByTestId('prompt').count();
  expect(prompts).toBeGreaterThan(0);
  for (let i = 0; i < prompts; i += 1) {
    const answer = talk.getByTestId('answer');
    for (const move of moves) await answer.getByText(move, { exact: true }).click();
    await answer.getByTestId('give-answer').click();
    // the answered prompt shows its reaction (beside the one "so far")
    await expect(talk.getByTestId('reaction')).toHaveCount(i + 2);
  }
  await expect(talk.getByTestId('answer')).toHaveCount(0);
  await talk.getByTestId('hold-talk').click();
  await expect(page.getByTestId('held-row').filter({ hasText: label })).toBeVisible();
  await expect(page.getByTestId('conversation')).toHaveCount(0);
}

test('pitch a client and hold a partner pay talk, without an LLM', async ({ page }) => {
  test.setTimeout(600_000);
  const slug = 'm28-talks';
  const made = await page.request.post(`/api/practice/pt-2008?slug=${slug}`);
  expect(made.ok()).toBeTruthy();
  await answerBlocking(page, slug);

  let months = 0; // June 2008 onward, until an RFP is pitched
  while (!(await pitchOne(page, slug))) {
    expect(months).toBeLessThan(5);
    await advanceMonths(page, slug, 1);
    months += 1;
  }
  await answerBlocking(page, slug);
  await hold(page, slug, 'Pitch meeting', ['Track record', 'Listen']);

  await advanceMonths(page, slug, 6 - months); // to December 2008
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/conversations`);
  await expect(page.getByTestId('date')).toHaveText('Dec 2008');
  await hold(page, slug, 'Pay talk', ['Recognise', 'Explain round']);
  await expect(page.getByTestId('held-row')).toHaveCount(2);
});
