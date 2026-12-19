// PT-M30d: shared helpers for the automated playtest harness.
//
// The harness plays Partner Track through its real screens with Playwright, as a new player
// would. It uses the UI for every decision and the API only to load saves (and, for the
// founding save, the CLI's `ptk new-game --seed 42`, because New Game has no seed field).
//
// It is not part of CI: nothing under docs/ is collected by `make check` or `make e2e`.
// Playwright is resolved from frontend/node_modules (run `pnpm install` there first).

import { createRequire } from 'node:module';
import { mkdirSync, appendFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const REPO = resolve(HERE, '..', '..', '..');
const require = createRequire(join(REPO, 'frontend', 'package.json'));
const { chromium } = require('@playwright/test');

export const WEB = process.env.PT_WEB ?? 'http://localhost:5173';
export const SHOTS = process.env.PT_SHOTS ?? resolve(HERE, '..', 'screens');

export async function launch() {
  const executablePath = process.env.PLAYWRIGHT_CHROMIUM_PATH;
  const browser = await chromium.launch({
    headless: process.env.PT_HEADED ? false : true,
    ...(executablePath ? { executablePath } : {}),
  });
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });
  return { browser, page };
}

// What the screen says, as a player reads it: the main area's text, blank lines squeezed.
export async function read(page, selector = 'main') {
  const loc = page.locator(selector).first();
  const text = (await loc.count()) ? await loc.innerText() : await page.locator('body').innerText();
  return text.replace(/\n{3,}/g, '\n\n').trim();
}

// Wait until the screen has settled: no Mantine loader, and the network idle.
export async function settle(page) {
  await page.waitForTimeout(1000);
  await page.waitForLoadState('networkidle').catch(() => {});
  await page
    .locator('.mantine-Loader-root')
    .first()
    .waitFor({ state: 'detached', timeout: 15_000 })
    .catch(() => {});
}

export async function go(page, path) {
  await page.goto(WEB + path);
  await settle(page);
}

// A screenshot at a decision: docs/playtest/screens/<session>/<nn>-<name>.jpg (JPEG keeps the
// repository small; full page so nothing below the fold is lost).
export async function shot(page, session, name) {
  const dir = join(SHOTS, session);
  mkdirSync(dir, { recursive: true });
  const file = join(dir, `${name}.jpg`);
  // The top 2,400 pixels of the page: the journal keeps the full text, so long lists are cut here.
  const height = await page.evaluate(() => document.documentElement.scrollHeight);
  const clip = { x: 0, y: 0, width: 1400, height: Math.min(height, 2400) };
  await page.screenshot({ path: file, fullPage: true, clip, type: 'jpeg', quality: 60 });
  return file;
}

// The session's journal: what each screen said before a decision, and what happened after.
export function journal(session) {
  const dir = join(SHOTS, session);
  mkdirSync(dir, { recursive: true });
  const file = join(dir, 'journal.md');
  writeFileSync(file, `# Session ${session}: harness journal\n\n`);
  return {
    note(heading, body = '') {
      appendFileSync(file, `## ${heading}\n\n${body}\n\n`);
    },
    screen(heading, text) {
      const clipped = text.length > 4000 ? text.slice(0, 4000) + '\n[...]' : text;
      appendFileSync(file, `### ${heading}\n\n\`\`\`text\n${clipped}\n\`\`\`\n\n`);
    },
  };
}

// Answer any blocking critical event the way the player decided (default: its first choice),
// then press Continue and wait for the turn to finish. Returns the advance's duration in ms.
export async function continueMonth(page, choose = 'Choose A') {
  // Continue from Overview, where a waiting critical decision opens as a dialog.
  const slug = page.url().split('/game/')[1]?.split('/')[0];
  if (slug) await go(page, `/game/${slug}`);
  const cont = page.getByRole('button', { name: 'Continue' });
  for (let k = 0; k < 10 && (await cont.isDisabled()); k += 1) {
    const dialog = page.getByRole('dialog');
    await dialog.getByRole('button', { name: choose }).first().click();
    await settle(page);
  }
  const t0 = Date.now();
  const advanced = page.waitForResponse(
    (r) => r.request().method() === 'POST' && /\/advance(\?|$)/.test(r.url()),
    { timeout: 600_000 },
  );
  await cont.click();
  const res = await advanced;
  await settle(page);
  return { ok: res.ok(), ms: Date.now() - t0, status: res.status() };
}

// The game's current month as the header shows it (for replay references).
export async function month(page) {
  const header = await page.locator('header').first().innerText().catch(() => '');
  const m = header.match(/(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}/);
  return m ? m[0] : '?';
}

// A Mantine Select, as a player uses it: open it by its label and read or pick an option.
export async function options(page, label) {
  await page.getByRole('combobox', { name: label }).first().click();
  await page.waitForTimeout(250);
  const opts = await page.getByRole('option').allInnerTexts();
  await page.keyboard.press('Escape');
  return opts;
}

export async function pick(page, label, option) {
  await page.getByRole('combobox', { name: label }).first().click();
  await page.getByRole('option', { name: option }).first().click();
  await page.waitForTimeout(250);
}

// Pitch an RFP or panel review on Market: the team (lead first) and the claims, as the form asks.
export async function pitch(page, client, team, claims) {
  const card = page
    .getByTestId('rfp-row')
    .filter({ has: page.getByRole('link', { name: client, exact: true }) })
    .first();
  const box = card.getByTestId('pitch-team');
  for (const name of team) {
    await box.focus();
    await page.keyboard.press('ArrowDown');
    await page.getByRole('option', { name: new RegExp('^' + name) }).first().click();
  }
  await page.keyboard.press('Escape');
  for (const c of claims) await card.getByLabel(c, { exact: true }).check();
  await card.getByTestId('pitch-button').click();
  await page.waitForTimeout(800);
}

// Holiday: play some months (or until a month) with the header's Holiday button. Returns the
// result line ("3 months, Jun 2005 to Sep 2005. Stopped because ...") and the time it took.
export async function holiday(page, opts) {
  await page.getByTestId('holiday-open').click();
  if (opts.months) {
    await page.getByTestId('holiday-months').fill(String(opts.months));
  } else {
    await page.getByText('Continue until').click();
    await page.getByTestId('holiday-year').fill(String(opts.year));
    await page.getByTestId('holiday-month').fill(String(opts.month));
  }
  const t0 = Date.now();
  await page.getByTestId('holiday-go').click();
  const result = page.getByTestId('holiday-result').or(page.getByRole('dialog').getByRole('alert'));
  await result.first().waitFor({ timeout: 3_600_000 });
  const text = await result.first().innerText();
  const ms = Date.now() - t0;
  await page.keyboard.press('Escape');
  await settle(page);
  return { text, ms };
}

// Answer an Inbox choice event by its title (A, B, ...), as the player decided.
export async function answer(page, title, choice) {
  const card = page.locator('div').filter({ hasText: title }).filter({ has: page.getByRole('button', { name: `Choose ${choice}` }) }).last();
  await card.getByRole('button', { name: `Choose ${choice}` }).first().click();
  await page.waitForTimeout(600);
}

// Staff a matter from its staffing board: add each person at the board's "Hours a month", or
// set the hours of someone already on the team. Returns any refusal the screen showed.
export async function staff(page, people) {
  const refusals = [];
  for (const [name, hours] of people) {
    const add = page.getByRole('button', { name: 'Add ' + name });
    if (await add.count()) {
      await page.getByRole('textbox', { name: 'Hours a month', exact: true }).fill(String(hours));
      await add.click();
    } else {
      const inp = page.getByRole('textbox', { name: 'Hours a month for ' + name });
      await inp.fill(String(hours));
      await inp
        .locator('xpath=ancestor::div[contains(@class,"mantine-Group-root")][1]')
        .getByRole('button', { name: 'Set' })
        .click();
    }
    await page.waitForTimeout(1500);
    const alerts = await page.locator('[role=alert]').allInnerTexts();
    if (alerts.length) refusals.push(`${name}: ${alerts.join(' / ').replace(/\n/g, ' ')}`);
  }
  await settle(page);
  return refusals;
}

// Interview a candidate on Recruitment (optionally check references), by name.
export async function interview(page, name, { references = false } = {}) {
  const row = page.getByRole('row').filter({ hasText: name }).first();
  await row.getByRole('button', { name: /^Interview/ }).click();
  await page.waitForTimeout(1000);
  if (references) {
    await row.getByRole('button', { name: 'References' }).click();
    await page.waitForTimeout(1000);
  }
  return (await row.innerText()).replace(/\s+/g, ' ');
}

// Make an offer from Recruitment's offer dialog; returns what the dialog said (the hint).
export async function offer(page, name, salary) {
  const row = page.getByRole('row').filter({ hasText: name }).first();
  await row.getByRole('button', { name: 'Make offer' }).click();
  const d = page.getByRole('dialog');
  await d.waitFor();
  if (salary) await d.getByRole('textbox').first().fill(String(salary));
  await page.waitForTimeout(1000);
  const said = (await d.innerText()).replace(/\n+/g, ' ');
  await d.getByRole('button', { name: 'Send offer' }).click();
  await page.waitForTimeout(1000);
  return said;
}

// Open a search on Recruitment with the form's role, channel and (for laterals) level.
export async function openSearch(page, { role, channel, level }) {
  if (role) await pick(page, 'Role', role);
  if (channel) await pick(page, 'Channel', channel);
  if (level) await pick(page, 'Level', level);
  await page.getByRole('button', { name: 'Open search' }).click();
  await page.waitForTimeout(1000);
}

// A session: one browser, one journal, and a step function that records what the screen said
// before each decision, the decision, and what the screen said after it.
export async function session(id, save, body) {
  const { browser, page } = await launch();
  const j = journal(id);
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  let n = 0;
  const step = async (title, { path, sel = 'main', before, act, after, shot: doShot = true }) => {
    n += 1;
    const tag = String(n).padStart(2, '0');
    if (path !== undefined) await go(page, `/game/${save}${path}`);
    const m = await month(page);
    j.note(`${tag}. ${m}: ${title}`, before ? `**Before:** ${before}` : '');
    j.screen(`What the screen said (${path === '' ? '/ (Overview)' : (path ?? 'current page')})`, await read(page, sel));
    if (doShot) await shot(page, id, `${tag}-${title.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 40)}`);
    let out;
    if (act) {
      try {
        out = await act(page);
      } catch (e) {
        out = { failed: String(e.message ?? e).split('\n')[0] };
      }
    }
    if (out !== undefined) j.note(`${tag}. result`, '```text\n' + JSON.stringify(out, null, 1) + '\n```');
    if (after) j.note(`${tag}. after`, `**After:** ${after}`);
    return out;
  };
  try {
    await body({ page, step, j });
  } finally {
    if (errors.length) j.note('Console errors', errors.join('\n'));
    await browser.close();
  }
}

// Answer several Inbox events; a title not found is reported, not fatal (events differ by run).
export async function answers(page, list) {
  const done = [];
  for (const [title, choice] of list) {
    try {
      await answer(page, title, choice);
      done.push(`${title}: ${choice}`);
    } catch {
      done.push(`${title}: not found`);
    }
  }
  await settle(page);
  return done;
}

// Counter a rival's approach on Partnership (partners) or Market (associates), by name, at the
// screen's default counter. Returns the row's text afterwards.
export async function counter(page, name, where = 'partnership') {
  const scope = page.getByTestId('approaches');
  const row = scope.locator(where === 'market' ? 'tr' : 'div').filter({ hasText: name }).filter({ has: page.getByRole('button', { name: 'Counter' }) }).last();
  await row.getByRole('button', { name: 'Counter' }).first().click();
  await settle(page);
  return (await scope.innerText()).split('\n').find((l) => l.includes(name)) ?? '';
}

// Set December proposals on Partnership: [[name, 'Equity' | 'Counsel' | 'Not this year']].
export async function vote(page, list) {
  for (const [name, track] of list) {
    const row = page.getByTestId('candidates').getByRole('row').filter({ hasText: name });
    await row.getByRole('button', { name: track, exact: true }).click();
    await settle(page);
  }
}

// Engage a lateral recruiter for a practice, run diligence on the named candidate, offer the ask.
export async function lateral(page, practice, name) {
  await pick(page, 'Practice', practice);
  await page.getByRole('button', { name: 'Engage a recruiter' }).click();
  await settle(page);
  const row = (b) => (name ? page.locator('tr, div').filter({ hasText: name }).filter({ has: page.getByRole('button', { name: b }) }).last() : page);
  await row('Diligence').getByRole('button', { name: 'Diligence' }).first().click();
  await settle(page);
  await row('Offer the ask').getByRole('button', { name: 'Offer the ask' }).first().click();
  await settle(page);
}

// Offices → Open an office. Selects that a city does not show (one jurisdiction, one presence)
// are skipped. Returns the new office's row.
export async function openOffice(page, o) {
  for (const [label, v] of [
    ['City', o.city],
    ['Jurisdiction', o.jurisdiction],
    ['Presence', o.presence],
    ['How', o.how],
    ['Practice', o.practice],
    ['From', o.from],
  ]) {
    if (v === undefined) continue;
    await pick(page, label, v);
    await page.waitForTimeout(300);
  }
  await page.getByTestId('open-submit').click();
  await settle(page);
  const err = await page.getByTestId('open-error').allInnerTexts();
  const rows = (await page.getByTestId('offices-table').innerText()).split('\n');
  return { err, row: rows.find((l) => l.startsWith(o.city)) ?? '' };
}

// Org: fill every vacant seat with the best-fit candidate who is free to take it.
export async function appointAll(page) {
  const done = [];
  const skip = new Set();
  for (let round = 0; round < 12; round++) {
    const boxes = page.getByTestId('seat-candidates');
    let did = false;
    for (let i = 0; i < (await boxes.count()) && !did; i++) {
      if (skip.has(i)) continue;
      const box = boxes.nth(i);
      if ((await box.getAttribute('placeholder')) === 'Nobody eligible' || (await box.inputValue())) continue;
      for (let k = 0; k < 5 && !did; k++) {
        await box.click();
        await page.waitForTimeout(300);
        const opts = page.getByRole('option');
        if (k >= (await opts.count())) {
          await page.keyboard.press('Escape');
          break;
        }
        const name = await opts.nth(k).innerText();
        await opts.nth(k).click();
        await page.getByTestId('seat-appoint').nth(i).click();
        await settle(page);
        const alert = (await page.locator('[role=alert]').allInnerTexts()).join(' / ');
        if (!/at most one seat|refused|cannot|elected/i.test(alert)) {
          done.push(name);
          did = true;
        }
      }
      if (!did) skip.add(i);
    }
    if (!did && skip.size >= (await boxes.count())) break;
  }
  return done;
}

// Automation: give every area that can be automated to the first owner its select offers.
export async function giveAll(page) {
  const done = [];
  const keys = await page.locator('[data-testid^=give-]').evaluateAll((es) => es.map((e) => e.getAttribute('data-testid').slice(5)));
  for (const key of keys) {
    try {
      await page.getByTestId(`owner-pick-${key}`).click({ timeout: 4000 });
      await page.waitForTimeout(300);
      const o = page.getByRole('option').first();
      const name = await o.innerText({ timeout: 3000 });
      await o.click();
      await page.getByTestId(`give-${key}`).click({ timeout: 4000 });
      await settle(page);
      done.push(`${key}: ${name}`);
    } catch {
      done.push(`${key}: no owner offered`);
      await page.keyboard.press('Escape');
    }
  }
  return done;
}

// Holiday `step` months at a time until `until` ("Dec 2017"), as the playtest did once it chose
// to delegate the routine: answer a blocking critical event with A, counter every open approach
// on Partnership, and log each stop's reason. Stops early for nothing else.
const ym = (t) => {
  const [mo, y] = t.split(' ');
  return Number(y) * 12 + 'JanFebMarAprMayJunJulAugSepOctNovDec'.indexOf(mo) / 3;
};
export async function holidayUntil(page, slug, until, step = 3) {
  const log = [];
  for (let i = 0; i < 80; i++) {
    await go(page, `/game/${slug}`);
    const m = await month(page);
    if (ym(m) >= ym(until)) break;
    if (await page.getByRole('button', { name: 'Continue' }).isDisabled()) {
      const d = page.getByRole('dialog');
      log.push(`critical, answered A: ${(await d.innerText()).split('\n').slice(0, 6).join(' / ')}`);
      await d.getByRole('button', { name: 'Choose A' }).first().click();
      await settle(page);
      continue;
    }
    const r = await holiday(page, { months: Math.min(step, ym(until) - ym(m)) });
    log.push(`${m}: ${r.text.replace(/\n/g, ' ')} (${r.ms} ms)`);
    if (/approach/i.test(r.text)) {
      for (let k = 0; k < 6; k++) {
        await go(page, `/game/${slug}/partnership`);
        const rows = page.getByTestId('approaches').locator('div').filter({ hasText: /open, / }).filter({ has: page.getByRole('button', { name: 'Counter' }) });
        if (!(await rows.count())) break;
        const row = rows.last();
        log.push(`  countered: ${(await row.innerText()).split('\n')[0]}`);
        await row.getByRole('button', { name: 'Counter' }).first().click();
        await settle(page);
      }
    }
  }
  return log;
}
