import { expect, type Page } from '@playwright/test';

// PT-M6: a critical event blocks Continue until it is answered (spec 15). Smoke tests that
// play many months answer one with its first choice, as a player in a hurry would.
export async function continueMonth(page: Page): Promise<void> {
  await answerDialog(page);
  // PT-M23: wait for the turn itself, not a fixed time. A January turn generates the rivals'
  // rosters (about 4 s on a CI runner), longer than an assertion's default wait.
  const advanced = page.waitForResponse(
    (r) => r.request().method() === 'POST' && r.url().endsWith('/advance'),
  );
  await page.getByRole('button', { name: 'Continue' }).click();
  expect((await advanced).ok()).toBe(true);
}

// PT-M19c: a new game's seed is random, so a blocking critical event may arrive in any month,
// the last one played included: answer it (choice A) before using the rest of the screen.
// PT-M30c fix: wait for the game itself after each answer, not a fixed time. Every request
// after a write reloads the state, and on a CI runner the game's re-read took 4.8 s (m1b's
// November 2005 bank event), close to an assertion's default wait. A second blocking event
// can wait behind the first (as `advanceMonths` knows), so each is answered in turn.
export async function answerDialog(page: Page): Promise<void> {
  const cont = page.getByRole('button', { name: 'Continue' });
  if (!(await cont.isDisabled())) return;
  for (let k = 0; k < 10; k += 1) {
    const reread = page.waitForResponse(
      (r) => r.request().method() === 'GET' && new URL(r.url()).pathname.endsWith('/game'),
    );
    await page.getByRole('dialog').getByRole('button', { name: 'Choose A' }).click();
    const game = (await (await reread).json()) as { blocking_event_id: number | null };
    if (game.blocking_event_id === null) break;
  }
  await expect(cont).toBeEnabled();
}

// PT-M7: play months through the API, answering a blocking critical event with choice A.
export async function advanceMonths(page: Page, slug: string, months: number): Promise<void> {
  for (let i = 0; i < months; i += 1) {
    // PT-M11: answer every blocking event (a second can wait behind the first)
    for (let k = 0; k < 10; k += 1) {
      const game = await (await page.request.get(`/api/saves/${slug}/game`)).json();
      if (game.blocking_event_id === null) break;
      const chose = await page.request.post(
        `/api/saves/${slug}/events/${game.blocking_event_id}/choose`,
        { data: { choice: 'A' } },
      );
      expect(chose.ok()).toBeTruthy();
    }
    const r = await page.request.post(`/api/saves/${slug}/advance`);
    expect(r.ok()).toBeTruthy();
  }
}

// PT-M16: answer a blocking critical event with choice A through the API (the practice save
// may open with one waiting; its dialog would cover the screen under test).
export async function answerBlocking(page: Page, slug: string): Promise<void> {
  const game = await (await page.request.get(`/api/saves/${slug}/game`)).json();
  if (game.blocking_event_id !== null) {
    const chose = await page.request.post(
      `/api/saves/${slug}/events/${game.blocking_event_id}/choose`,
      { data: { choice: 'A' } },
    );
    expect(chose.ok()).toBeTruthy();
  }
}
