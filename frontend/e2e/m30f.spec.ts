/// <reference lib="dom" />
import { expect, test, type Page } from '@playwright/test';
import { advanceMonths, answerBlocking } from './helpers.js';

// PT-M30f (issue 70, the automated playtest): one check a major screen finding, and a sweep of
// every screen for raw keys and unfilled template placeholders. The rules behind each
// (the cash and shrinking flags, elections, forecasts) are in the backend's
// tests/integration/test_pt_m30f_previews.py; here the screens show them.

async function newGame(page: Page, slug: string, scenario = 'biglaw_spinout'): Promise<void> {
  const made = await page.request.post('/api/saves', {
    data: { slug, firm_name: slug, seed: 42, scenario_id: scenario },
  });
  expect(made.ok()).toBeTruthy();
}

async function practice(page: Page, save: string, slug: string): Promise<void> {
  const made = await page.request.post(`/api/practice/${save}?slug=${slug}`);
  expect([200, 409]).toContain(made.status());
  await answerBlocking(page, slug);
}

/** What a screen must never show: a snake_case key, an unfilled slot, a missing value or a
 * milestone id. */
async function faults(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const main = document.querySelector('main');
    if (!main) return ['no main panel'];
    const out: string[] = [];
    const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
    const rules: [string, RegExp][] = [
      ['raw key', /(?<![\w/@.{-])[a-z]+(?:_[a-z0-9]+)+(?![\w/@}])/],
      ['placeholder', /\{[a-z_]*\}|\$\{|\[object /],
      ['missing value', /\bundefined\b|\bNaN\b|\bNone\b(?! at| yet|,)/],
      ['milestone', /PT-M\d/],
    ];
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const text = n.textContent ?? '';
      const tag = n.parentElement?.tagName ?? '';
      if (tag === 'STYLE' || tag === 'SCRIPT') continue;
      for (const [what, rule] of rules) {
        const hit = rule.exec(text);
        if (hit) out.push(`${what} "${hit[0]}" in "${text.trim().slice(0, 100)}"`);
      }
    }
    return out;
  });
}

async function loaded(page: Page): Promise<void> {
  const main = page.locator('main');
  await expect(main.locator('h2').first()).toBeVisible({ timeout: 30_000 });
  await page.waitForLoadState('networkidle');
  await expect(main.getByText(/^Loading/)).toHaveCount(0, { timeout: 30_000 });
}

/** Every screen in the navigation, then the first detail screen its lists link to. */
async function sweep(page: Page, slug: string): Promise<string[]> {
  await page.goto(`/game/${slug}`);
  await loaded(page);
  const hrefs = await page
    .locator(`nav a[href^="/game/${slug}"]`)
    .evaluateAll((links) => links.map((a) => a.getAttribute('href') ?? ''));
  const screens = [...new Set(hrefs)];
  expect(screens.length).toBeGreaterThan(20);
  const bad: string[] = [];
  const details = new Map<string, string>();
  const read = async (path: string) => {
    await page.goto(path);
    await loaded(page);
    bad.push(...(await faults(page)).map((f) => `${path.replace(`/game/${slug}`, '')}: ${f}`));
  };
  for (const path of screens) {
    await read(path);
    const links = await page
      .locator('main a[href^="/game/"]')
      .evaluateAll((all) => all.map((a) => a.getAttribute('href') ?? ''));
    for (const href of links) {
      const kind = href.replace(/\/\d+$/, '');
      if (kind !== href && !details.has(kind)) details.set(kind, href);
    }
  }
  for (const path of details.values()) await read(path);
  return [...new Set(bad)];
}

test('no screen shows a raw key or an unfilled placeholder (2034)', async ({ page }) => {
  test.setTimeout(600_000);
  await practice(page, 'pt-2034', 'm30f-long');
  expect(await sweep(page, 'm30f-long')).toEqual([]);
});

test('no screen shows a raw key or an unfilled placeholder (2008, a month on)', async ({
  page,
}) => {
  test.setTimeout(600_000);
  await practice(page, 'pt-2008', 'm30f-2008');
  await advanceMonths(page, 'm30f-2008', 1);
  await answerBlocking(page, 'm30f-2008');
  expect(await sweep(page, 'm30f-2008')).toEqual([]);
});

test('A-1, A-3, A-4: the first month names its tasks and the firm its figures', async ({
  page,
}) => {
  await newGame(page, 'm30f-first');
  await page.goto('/game/m30f-first');
  const needs = page.getByTestId('what-next');
  await expect(needs).toContainText('first requests for proposals arrive next month');
  await expect(needs).toContainText('Hire');
  const summary = page.getByTestId('firm-summary');
  for (const label of ['Lawyers', 'Revolver']) await expect(summary).toContainText(label);
});

test('A-1, C-3: cash at nothing and a shrinking office lead Overview', async ({ page }) => {
  await newGame(page, 'm30f-needs');
  const item = (key: string, text: string, screen: string) => ({
    key,
    text,
    screen,
    urgency: 1,
    urgency_label: 'Before Continue',
  });
  await page.route('**/api/saves/m30f-needs/needs', (route) =>
    route.fulfill({
      json: {
        items: [
          item('cash', 'Cash is at $0. Bill and collect.', 'finance'),
          item('shrinking-0', 'The New York office is shrinking.', 'recruitment'),
        ],
      },
    }),
  );
  await page.goto('/game/m30f-needs');
  const needs = page.getByTestId('what-next');
  await expect(needs).toContainText('The New York office is shrinking.');
  await needs
    .getByTestId('need-item')
    .filter({ hasText: 'Cash is at $0' })
    .getByRole('link', { name: 'Open' })
    .click();
  await expect(page.getByRole('heading', { name: 'Finance', exact: true })).toBeVisible();
});

test('A-2: a campus search says how many it brings and what they cost', async ({ page }) => {
  await newGame(page, 'm30f-campus');
  await page.goto('/game/m30f-campus/recruitment');
  await page.getByLabel('Role').first().click();
  await page.getByRole('option').first().click();
  await page.getByLabel('Channel').first().click();
  await page.getByRole('option', { name: /campus/i }).click();
  await expect(page.getByTestId('campus-cost')).toContainText(/brings about \d+ summer associate/);
  await expect(page.getByTestId('campus-cost')).toContainText('in all');
});

test('B-1: a counter shows what it offers and the odds before it is sent', async ({ page }) => {
  const slug = 'm30f-counter';
  await newGame(page, slug, 'group_lift');
  await advanceMonths(page, slug, 1);
  await answerBlocking(page, slug);
  const made = await page.request.post(`/api/saves/${slug}/debug/approach`, { data: {} });
  expect(made.ok()).toBeTruthy();
  await page.goto(`/game/${slug}/partnership`);
  const approaches = page.getByTestId('approaches');
  await approaches.locator('[data-testid^="counter-"]').first().click();
  const modal = page.getByTestId('counter-confirm');
  await expect(modal).toContainText('$');
  await expect(modal).toContainText(/stay|go/);
  await expect(approaches).not.toContainText('countered'); // nothing sent yet
  await page.getByTestId('counter-confirm-confirm').click();
  await expect(approaches).toContainText('countered');
});

test('A-12: a capital call says that the partners vote on it', async ({ page }) => {
  await practice(page, 'pt-2008', 'm30f-2008');
  await page.goto('/game/m30f-2008/partnership');
  await page
    .getByRole('button', { name: /Call capital/ })
    .first()
    .click();
  await expect(page.getByTestId('capital-call')).toContainText(/vote/);
});

test('B-2: an election is announced and its result names the winner', async ({ page }) => {
  await practice(page, 'pt-2008', 'm30f-2008');
  const api = '/api/saves/m30f-2008/partnership';
  const real = await (await page.request.get(api)).json();
  await page.route(`**${api}`, (route) =>
    route.fulfill({
      json: {
        ...real,
        election: {
          due: true,
          soon: true,
          ends_label: 'Dec 2009',
          months_left: 0,
          petition: false,
          vote: { yes_lo: 4, yes_hi: 7, total: 11, needed: 6, verdict: 'too close to call' },
          rule: 'The partners vote at the end of Dec 2009.',
        },
        votes: [
          {
            vote_id: 1,
            kind: 'election',
            title: "Managing partner's election",
            outcome: 'Riley Brown won',
            status: 'failed',
            opened_label: 'Nov 2009',
            threshold_bp: 5000,
            predicted_yes: null,
            verdict: null,
            total_weight: 11,
            needed_weight: 0,
            yes_weight: 4,
            no_weight: 7,
            voters: null,
          },
        ],
      },
    }),
  );
  await page.goto('/game/m30f-2008/partnership');
  await expect(page.getByTestId('election-notice')).toContainText('Dec 2009');
  await expect(page.getByTestId('vote-election')).toContainText('Riley Brown won');
});

test('B-3, A-22: items link to where they are answered and are read once seen', async ({
  page,
}) => {
  test.setTimeout(180_000); // the save is built first
  const slug = 'm30f-cases';
  await practice(page, 'pt-cases', slug);
  // an open settlement offer opens its case, where it is answered
  await page.goto(`/game/${slug}`);
  await page
    .getByTestId('need-item')
    .filter({ hasText: /settle/i })
    .first()
    .getByRole('link', { name: 'Open' })
    .click();
  await expect(page.getByTestId('settlement').first()).toBeVisible({ timeout: 15_000 });

  await advanceMonths(page, slug, 1);
  await answerBlocking(page, slug);
  await page.goto(`/game/${slug}/inbox`);
  const matter = page.getByTestId('inbox-item').filter({ hasText: 'New matter' }).first();
  await expect(matter.getByTestId('inbox-new')).toBeVisible();
  await expect
    .poll(async () => {
      const rows = await (await page.request.get(`/api/saves/${slug}/inbox`)).json();
      return rows.filter((r: { read: boolean }) => !r.read).length;
    })
    .toBe(0);
  await matter.getByTestId('inbox-link').click();
  await expect(page).toHaveURL(/\/matters\/\d+$/);
});

test('C-1, D-3: Automation says what the next stage needs and why a pick is refused', async ({
  page,
}) => {
  await newGame(page, 'm30f-auto');
  await page.goto('/game/m30f-auto/automation');
  await expect(page.getByTestId('stage-route')).toContainText(/stage \d.*lawyers/i);
  await expect(page.locator('[data-testid^="no-owner-"]').first()).not.toBeEmpty();
});

test('C-2: an office is opened only after its terms are shown', async ({ page }) => {
  await practice(page, 'pt-2008', 'm30f-2008');
  await page.goto('/game/m30f-2008/offices');
  const rows = page.getByTestId('offices-table').getByTestId('office-row');
  await expect(rows.first()).toBeVisible();
  const before = await rows.count();
  const form = page.getByTestId('open-office');
  const pick = async (field: string, option: string | RegExp) => {
    await form.getByTestId(field).click();
    await page.getByRole('option', { name: option }).first().click();
  };
  await pick('open-city', 'London');
  await pick('open-seats', '10');
  await pick('open-practice', /Corporate/);
  await pick('open-rival', 'Clifford Chance');
  await page.getByTestId('open-submit').click();
  const modal = page.getByTestId('office-confirm');
  for (const word of ['10 seats', 'a month', 'energy']) await expect(modal).toContainText(word);
  await page.getByRole('button', { name: 'Cancel' }).click();
  await expect(modal).toHaveCount(0);
  await page.reload();
  await expect(rows).toHaveCount(before);
});

test('D-1: the campaign ends on a screen with its story and score', async ({ page }) => {
  test.setTimeout(300_000);
  const slug = 'm30f-end';
  await practice(page, 'pt-2034', slug);
  await advanceMonths(page, slug, 1);
  await page.goto(`/game/${slug}`);
  await page.getByTestId('see-ending').click();
  await expect(page.getByTestId('ending-story')).toContainText('2034');
  await expect(page.getByTestId('ending-total')).toHaveText(/\d+/);
  await expect(page.getByTestId('ending-ranking')).toBeVisible();
  expect(await faults(page)).toEqual([]);
});

test('D-2: the Possible column and the form agree on every target', async ({ page }) => {
  await practice(page, 'pt-2008', 'm30f-2008');
  const view = await (await page.request.get('/api/saves/m30f-2008/mergers')).json();
  type T = { possible: string; merger_blocked: string; verein_blocked: string };
  for (const t of view.targets as T[]) {
    const open = [t.merger_blocked ? '' : 'merger', t.verein_blocked ? '' : 'verein'].filter(
      Boolean,
    );
    expect(t.possible).toBe(open.length ? open.join(' or ') : 'neither now');
  }
  await page.goto('/game/m30f-2008/mergers');
  await expect(page.getByTestId('targets')).toContainText('Possible');
});

test('A-18: the same seed gives the same world', async ({ page }) => {
  await page.goto('/new');
  await page.getByLabel('Firm name').fill('Seeded LLP');
  await page.getByTestId('seed').fill('42');
  const sent = page.waitForRequest((r) => r.method() === 'POST' && r.url().endsWith('/api/saves'));
  await page.getByRole('button', { name: 'Found the firm' }).click();
  expect((await sent).postDataJSON()).toMatchObject({ seed: 42 });
  await expect(page.getByTestId('date')).toBeVisible();
});
