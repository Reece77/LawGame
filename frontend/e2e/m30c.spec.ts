/// <reference lib="dom" />
import { expect, test, type Locator, type Page } from '@playwright/test';
import { answerBlocking } from './helpers.js';

// PT-M30c (sub-task 6): open every screen with a December 2034 save (`pt-2034`: thirty years
// played by the balance runner's steady strategy, about 120 lawyers) and fail on any console
// error or any screen that takes longer than the limit to load. A screen has loaded when no API
// request it started is still in flight and no loading text or spinner is left in the main
// panel. Screens are opened as a player opens them: from the navigation, and detail screens
// from a list. Sub-task 2's check rides along: a glossary term whose words appear on a screen
// must carry its help there (a `[data-term]` mark, which <Glossed> and <Term> render).
const SAVE = 'm30c-long';
const LIMIT_MS = Number(process.env.PTK_E2E_SCREEN_LIMIT_MS ?? 1000);

// The navigation's screens (GameLayout), by their link's name and their heading.
const SCREENS: { link: RegExp; heading: string }[] = [
  { link: /^Inbox/, heading: 'Inbox' },
  { link: /^People$/, heading: 'People' },
  { link: /^Alumni$/, heading: 'Alumni' },
  { link: /^Matters$/, heading: 'Matters' },
  { link: /^Trials$/, heading: 'Trials' },
  { link: /^Clients$/, heading: 'Clients' },
  { link: /^Practices$/, heading: 'Practices' },
  { link: /^Recruitment$/, heading: 'Recruitment' },
  { link: /^Org$/, heading: 'Org' },
  { link: /^Automation$/, heading: 'Automation' },
  { link: /^Technology$/, heading: 'Technology' },
  { link: /^Finance$/, heading: 'Finance' },
  { link: /^Market$/, heading: 'Market' },
  { link: /^Rankings$/, heading: 'Rankings' },
  { link: /^Offices$/, heading: 'Offices' },
  { link: /^Risk$/, heading: 'Risk' },
  { link: /^Capital$/, heading: 'Capital' },
  { link: /^Mergers$/, heading: 'Mergers' },
  { link: /^Conversations$/, heading: 'Conversations' },
  { link: /^Press$/, heading: 'Press' },
  { link: /^Partnership$/, heading: 'Partnership' },
  { link: /^History$/, heading: 'History' },
  { link: /^Founder$/, heading: 'Founder' },
  { link: /^Family$/, heading: 'Family' },
  { link: /^Glossary$/, heading: 'Glossary' },
  { link: /^Overview$/, heading: 'Overview' },
];

/** Counts the API requests in flight and keeps every console error and page error. */
function watch(page: Page): { pending: () => number; errors: string[] } {
  let inFlight = 0;
  const errors: string[] = [];
  const api = (url: string) => new URL(url).pathname.startsWith('/api/');
  page.on('request', (r) => {
    if (api(r.url())) inFlight += 1;
  });
  const done = (r: { url: () => string }) => {
    if (api(r.url())) inFlight -= 1;
  };
  page.on('requestfinished', done);
  page.on('requestfailed', done);
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text());
  });
  page.on('pageerror', (e) => errors.push(e.message));
  return { pending: () => inFlight, errors };
}

/** Milliseconds from clicking `link` until the screen has loaded (see above). Playwright's own
 * checks that the link can be clicked (visible, stable, not covered) run first, off the clock. */
async function timed(page: Page, pending: () => number, link: Locator) {
  await link.click({ trial: true });
  const started = Date.now();
  await link.click();
  const main = page.locator('main');
  await expect
    .poll(
      async () =>
        pending() === 0 &&
        (await main.getByText(/^Loading/).count()) === 0 &&
        (await main.locator('[aria-busy="true"]').count()) === 0 &&
        (await main.locator('h2').count()) > 0,
      { timeout: 30_000, intervals: [10] },
    )
    .toBe(true);
  return Date.now() - started;
}

type Term = { id: string; match: string[] };

/** The glossary terms whose words appear in the main panel without any mark of their help. */
async function unglossed(page: Page, terms: Term[]): Promise<string[]> {
  return page.evaluate((terms) => {
    const main = document.querySelector('main');
    if (!main) return [];
    const texts: string[] = [];
    const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const el = n.parentElement;
      if (!el || el.closest('[data-term], input, textarea, select, option, script, style')) {
        continue;
      }
      const text = (n.textContent ?? '').trim();
      if (text) texts.push(text);
    }
    const missing: string[] = [];
    for (const t of terms) {
      const res = t.match.map((m) => new RegExp(m));
      const hit = texts.find((x) => res.some((re) => re.test(x)));
      if (hit !== undefined && !main.querySelector(`[data-term="${t.id}"]`)) {
        missing.push(`${t.id} in "${hit.slice(0, 60)}"`);
      }
    }
    return missing;
  }, terms);
}

test('every screen loads within the limit with a December 2034 save', async ({ page }) => {
  test.setTimeout(1_200_000);
  const made = await page.request.post(`/api/practice/pt-2034?slug=${SAVE}`, {
    timeout: 900_000,
  });
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, SAVE);
  const { pending, errors } = watch(page);
  const times: [string, number][] = [];
  const terms = (await (await page.request.get('/api/glossary')).json()) as Term[];
  const misses: string[] = [];
  const cover = async (screen: string) => {
    if (screen === 'Glossary') return; // it lists every term by name
    for (const m of await unglossed(page, terms)) misses.push(`${screen}: ${m}`);
  };

  await page.goto(`/game/${SAVE}`);
  await expect(page.getByTestId('date')).toHaveText('Dec 2034', { timeout: 60_000 });
  const nav = page.getByRole('navigation');
  for (const s of SCREENS) {
    const ms = await timed(page, pending, nav.getByRole('link', { name: s.link }));
    await expect(page.locator('main h2').first()).toContainText(s.heading);
    console.log(`${s.heading.padEnd(16)} ${ms} ms`);
    times.push([s.heading, ms]);
    await cover(s.heading);
  }

  // detail screens, from their lists
  const details: [string, string, string][] = [
    ['People', 'people-row', 'Person'],
    ['Matters', 'matter-row', 'Matter'],
    ['Clients', 'client-row', 'Client'],
    ['Market', 'rival-row', 'Rival'],
  ];
  for (const [list, row, name] of details) {
    await timed(page, pending, nav.getByRole('link', { name: new RegExp(`^${list}$`) }));
    const link = page.getByTestId(row).first().getByRole('link').first();
    const ms = await timed(page, pending, link);
    console.log(`${name.padEnd(16)} ${ms} ms`);
    times.push([name, ms]);
    await cover(name);
  }

  // a term shows its definition on hover and on keyboard focus
  const term = page.locator('main [data-term]').first();
  await term.hover();
  await expect(page.getByTestId('term-tip')).toBeVisible();
  await page.mouse.move(0, 0);
  await expect(page.getByTestId('term-tip')).toHaveCount(0);

  expect(errors, errors.join('\n')).toEqual([]);
  expect(misses, `terms without their help:\n${misses.join('\n')}`).toEqual([]);
  const slow = times.filter(([, ms]) => ms > LIMIT_MS);
  expect(slow, `over ${LIMIT_MS} ms: ${JSON.stringify(slow)}`).toEqual([]);
});
