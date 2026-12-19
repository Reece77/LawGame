// PT-M30d: look at one screen, as a player would, and optionally act on it.
//
//   node docs/playtest/harness/look.mjs /game/pt1-founding/inbox
//   node docs/playtest/harness/look.mjs /game/pt1-founding --do steps.mjs --shot A/01-overview
//   node docs/playtest/harness/look.mjs /game/pt1-founding --js "await page.getByText('Show me').click()"
//
// Prints the screen's text (after the optional steps) and, with --shot, saves a screenshot.
// A steps module exports `default async (page, h) => {}`, where h is lib.mjs. Used to explore
// before each decision; the session scripts replay the decisions taken.

import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as h from './lib.mjs';

const args = process.argv.slice(2);
const path = args[0] ?? '/';
const opt = (k) => {
  const i = args.indexOf(k);
  return i >= 0 ? args[i + 1] : undefined;
};

const { browser, page } = await h.launch();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('response', (r) => {
  if (r.status() >= 400) errors.push(`${r.status()} ${r.request().method()} ${r.url()}`);
});
try {
  await h.go(page, path);
  const steps = opt('--do');
  if (steps) {
    const mod = await import(pathToFileURL(resolve(steps)).href);
    await mod.default(page, h);
    await h.settle(page);
  }
  const js = opt('--js');
  if (js) {
    const fn = new Function('page', 'h', `return (async () => { ${js} })();`);
    const out = await fn(page, h);
    if (out !== undefined) console.log('[js] ' + JSON.stringify(out));
    await h.settle(page);
  }
  const sel = opt('--sel') ?? 'body';
  console.log(await h.read(page, sel));
  const s = opt('--shot');
  if (s) {
    const [session, name] = s.split('/');
    console.log('\n[shot] ' + (await h.shot(page, session, name)));
  }
} catch (e) {
  console.log('[failed] ' + String(e.message ?? e).split('\n')[0]);
  process.exitCode = 1;
} finally {
  if (errors.length) console.log('\n[errors]\n' + errors.join('\n'));
  await browser.close();
}
