/// <reference lib="dom" />
import { expect, test, type Locator, type Page } from '@playwright/test';
import { answerBlocking } from './helpers.js';
import { gateScreens, ratioCap, type Gate, type Reading } from './screen-gate.js';

// PT-M30c (sub-task 6): open every screen with a December 2034 save (`pt-2034`: thirty years
// played by the balance runner's steady strategy, about 120 lawyers) and fail on any console
// error or any screen that takes longer than the limit to load. A screen has loaded when its own
// heading leads the main panel, no API request is in flight and no loading text or spinner is
// left, and that has held for `SETTLE_MS` (`settled`). Screens are opened as a player opens
// them: from the navigation, and detail screens from a list; each is opened `ROUNDS` times and
// read at its fastest. The limit is relative to the runner (`GATE`, `screen-gate.ts`).
// Sub-task 2's check rides along: a glossary term whose words appear on a screen must carry its
// help there (a `[data-term]` mark, which <Glossed> and <Term> render).
//
// PT-M30c fix (2026-12-21): the first version stopped the clock as soon as any heading was
// present with nothing loading, which the screen being left still showed, and stamped each
// check before the page had answered it; many readings were of the previous screen, and
// Offices' 3-4 s render read about 100 ms.
const SAVE = 'm30c-long';
const LIMIT_MS = Number(process.env.PTK_E2E_SCREEN_LIMIT_MS ?? 1000);
const SETTLE_MS = 50; // a screen counts as loaded once its loaded state has held this long
const ROUNDS = 3; // opens of each screen; its reading is the fastest (as T12's fastest of five)

// PT-M30c fix (Reece, 2026-12-21): the limit is relative to the runner (`screen-gate.ts`).
// Capital is the reference: of the screens, its reading was the steadiest and every other
// screen's ratio to it the least scattered, in eleven local jobs (median spread of log ratios
// 0.18) and three CI runs (0.09). It keeps the absolute limit. Its reading on the reference
// machine is the median of five local `m30c` jobs on PT-M30b's save, each the fastest of three
// opens: 117, 118, 121, 128 and 141 ms. Every other screen may take up to the limit over that
// (1,000 / 121 = 8.26) times the reference's reading in the same run, which is the limit on the
// reference machine. The largest ratios were Org's 4.99 locally and People's 3.55 on CI.
// Rankings, first chosen, read 159-410 ms locally and failed a job (Org at 3.80 times it). A
// cap per screen at its own ratio plus 25%, as T12's, failed three of five jobs when each was
// held out: one job's readings vary about 20% between screens, against T12's few per cent.
const GATE: Gate = { reference: 'Capital', limitMs: LIMIT_MS, referenceLocalMs: 121 };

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

/** Waits until the screen whose heading `opened` accepts has loaded (see above) and returns
 * when that began (`Date.now()`): its own heading leads the main panel, so a screen being left
 * is never taken for it; no API request is in flight and no loading text or spinner is left;
 * and that still holds at least `SETTLE_MS` later, so a screen whose first answer starts another
 * request is waited for to the end of the last. Each check is stamped when the page has answered
 * it, so time the page spends rendering counts. */
async function settled(page: Page, pending: () => number, opened: (heading: string) => boolean) {
  const main = page.locator('main');
  let since = -1;
  await expect
    .poll(
      async () => {
        const headings = await main.locator('h2').allTextContents();
        const loaded =
          headings.length > 0 &&
          opened(headings[0]) &&
          (await main.getByText(/^Loading/).count()) === 0 &&
          (await main.locator('[aria-busy="true"]').count()) === 0 &&
          pending() === 0;
        const now = Date.now();
        if (!loaded) since = -1;
        else if (since < 0) since = now;
        return since >= 0 && now - since >= SETTLE_MS;
      },
      { timeout: 30_000, intervals: [10] },
    )
    .toBe(true);
  return since;
}

/** Milliseconds from clicking `link` until the screen it opens has `settled`. Playwright's own
 * checks that the link can be clicked (visible, stable, not covered) run first, off the clock. */
async function timed(
  page: Page,
  pending: () => number,
  link: Locator,
  opened: (heading: string) => boolean,
) {
  await link.click({ trial: true });
  const started = Date.now();
  await link.click();
  return (await settled(page, pending, opened)) - started;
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
  const terms = (await (await page.request.get('/api/glossary')).json()) as Term[];
  const misses: string[] = [];
  const cover = async (screen: string) => {
    if (screen === 'Glossary') return; // it lists every term by name
    for (const m of await unglossed(page, terms)) misses.push(`${screen}: ${m}`);
  };

  await page.goto(`/game/${SAVE}`);
  await expect(page.getByTestId('date')).toHaveText('Dec 2034', { timeout: 60_000 });
  // the landing screen's own requests finish before the first screen is timed
  await settled(page, pending, (h) => h.trim().startsWith('Overview'));
  const nav = page.getByRole('navigation');
  // detail screens, from their lists
  const details: [string, string, string][] = [
    ['People', 'people-row', 'Person'],
    ['Matters', 'matter-row', 'Matter'],
    ['Clients', 'client-row', 'Client'],
    ['Market', 'rival-row', 'Rival'],
  ];
  // every screen is opened ROUNDS times, in order; its reading is its fastest open
  const best = new Map<string, number>();
  const keep = (screen: string, ms: number, round: number) => {
    console.log(`${screen.padEnd(16)} ${String(ms).padStart(5)} ms (round ${round + 1})`);
    best.set(screen, Math.min(best.get(screen) ?? Infinity, ms));
  };
  for (let round = 0; round < ROUNDS; round++) {
    for (const s of SCREENS) {
      const ms = await timed(page, pending, nav.getByRole('link', { name: s.link }), (h) =>
        h.trim().startsWith(s.heading),
      );
      await expect(page.locator('main h2').first()).toContainText(s.heading);
      keep(s.heading, ms, round);
      if (round === 0) await cover(s.heading);
    }
    for (const [list, row, name] of details) {
      const toList = nav.getByRole('link', { name: new RegExp(`^${list}$`) });
      await timed(page, pending, toList, (h) => h.trim().startsWith(list));
      const link = page.getByTestId(row).first().getByRole('link').first();
      const ms = await timed(page, pending, link, (h) => !h.trim().startsWith(list));
      keep(name, ms, round);
      if (round === 0) await cover(name);
    }
  }
  const times: Reading[] = [...best.entries()];

  // a term shows its definition on hover and on keyboard focus
  const term = page.locator('main [data-term]').first();
  await term.hover();
  await expect(page.getByTestId('term-tip')).toBeVisible();
  await page.mouse.move(0, 0);
  await expect(page.getByTestId('term-tip')).toHaveCount(0);

  expect(errors, errors.join('\n')).toEqual([]);
  expect(misses, `terms without their help:\n${misses.join('\n')}`).toEqual([]);
  const { lines, failures } = gateScreens(times, GATE);
  console.log(lines.join('\n'));
  expect(failures, failures.join('\n')).toEqual([]);
});

// PT-M30c fix: the gate itself, without a browser (as PT-M23a's planted-sleep test for T12).
// Every screen at four fifths of the cap passes; one screen alone twice as slow fails; every
// screen twice as slow (a slow runner) passes; a runner slow enough to take the reference over
// the limit fails on the reference alone.
test('the screens gate fails on one slow screen and passes on a slow runner', () => {
  const ref = GATE.referenceLocalMs;
  const others = [...SCREENS.map((s) => s.heading), 'Person', 'Matter', 'Client', 'Rival'].filter(
    (s) => s !== GATE.reference,
  );
  const base: Reading[] = [
    [GATE.reference, ref],
    ...others.map((s): Reading => [s, Math.round(ratioCap(GATE) * ref * 0.8)]),
  ];
  expect(gateScreens(base, GATE).failures).toEqual([]);
  expect(base.every(([s, ms]) => s === GATE.reference || ms <= LIMIT_MS)).toBe(true);
  for (const screen of others) {
    const slowed = base.map(([s, ms]): Reading => [s, s === screen ? ms * 2 : ms]);
    expect(gateScreens(slowed, GATE).failures, screen).toHaveLength(1);
  }
  const runner = base.map(([s, ms]): Reading => [s, ms * 2]);
  expect(gateScreens(runner, GATE).failures).toEqual([]);
  const k = Math.ceil((LIMIT_MS + 1) / ref); // slow enough to take the reference over the limit
  const crawl = base.map(([s, ms]): Reading => [s, ms * k]);
  expect(gateScreens(crawl, GATE).failures).toEqual([
    `${GATE.reference} (reference) ${ref * k} ms over ${LIMIT_MS} ms`,
  ]);
});
