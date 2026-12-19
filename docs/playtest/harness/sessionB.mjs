// PT-M30d session B, the 2008 crisis: the pt-2008 practice save (June 2008), played month by month
// from September 2008 to March 2009, then three months at a time to December 2010.
//
//   PTK_SAVE_DIR=<dir> node docs/playtest/harness/sessionB.mjs
//
// The save is made as a player would, from the practice-save command (`ptk practice-save pt-2008`,
// which is also what Main menu's "Practice scenarios" loads). Events are answered by title; a
// title that does not come up in a run is journaled as "not found", so a replay that drifts
// still reaches December 2010. Output: docs/playtest/screens/B/.

import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import * as h from './lib.mjs';

const SAVE = process.env.PT_SAVE ?? 'pt1-crisis';
execFileSync('uv', ['run', 'ptk', 'practice-save', 'pt-2008', '--name', SAVE], {
  cwd: join(h.REPO, 'backend'),
  stdio: 'inherit',
});

const cont = (page) => h.continueMonth(page);
const ans = (list) => (page) => h.answers(page, list);

await h.session('B', SAVE, async ({ page, step }) => {
  // June 2008: read first, predict
  await step('jun 2008 overview', {
    path: '',
    before: 'Predict before advancing: which practices suffer and which gain?',
    after: 'Cash $16.3M; no lawyers, revenue or PEP on Overview.',
  });
  await step('jun 2008 practices', {
    path: '/practices',
    after:
      'Prediction: suffer Corporate, PE, Capital markets, Banking, Real estate; gain Restructuring, Litigation, White collar. Our revenue $0 everywhere (no history in the practice save).',
  });
  await step('jun 2008 finance', { path: '/finance', after: '2007 fees $3.28M for 59 lawyers.' });
  await step('jun 2008 partnership', { path: '/partnership', after: '11 equity partners projected $9,582.' });

  // July to August 2008
  await step('continue jul 2008', { act: cont, after: 'Critical: Evans Medical threatens to leave; A, fly out.' });
  await step('inbox jul 2008', { path: '/inbox', act: ans([['AIG', 'A']]) });
  await step('continue aug 2008', { act: cont });
  await step('continue sep 2008', { act: cont, after: 'Lehman month: "For once nothing is on fire".' });
  await step('inbox sep 2008', {
    path: '/inbox',
    act: ans([
      ['on the brink', 'B'],
      ['Clinic Director', 'B'],
    ]),
  });
  await step('continue oct 2008', { act: cont });
  await step('practices oct 2008', { path: '/practices', after: 'Demand: Corporate, PE, Banking and Real estate down; Restructuring up.' });
  await step('continue nov 2008', { act: cont });

  // November 2008: capacity, pay, rates, counter-cyclical lateral
  await step('overview nov 2008', {
    path: '',
    before: 'Utilisation 53%. Looking for lay off / cut hours / defer the class.',
    after: 'None exists for the player. Carry the associates.',
  });
  await step('pay lag 95', {
    path: '/recruitment',
    act: async (p) => {
      await p.getByText('Lag', { exact: true }).click();
      await p.getByLabel('% of market').fill('95');
      await p.getByRole('button', { name: 'Set pay policy' }).click();
      await h.settle(p);
    },
  });
  await step('rate rise 0', {
    path: '/org',
    act: async (p) => {
      const sw = p.getByTestId('rate-market');
      if (await sw.isChecked()) await sw.click({ force: true });
      await p.getByTestId('rate-rise').fill('0');
      await p.getByTestId('rate-save').click();
      await h.settle(p);
    },
  });
  await step('lateral restructuring', {
    path: '/partnership',
    before: 'Counter-cyclical: a restructuring partner with a book.',
    act: (p) => h.lateral(p, 'Restructuring and insolvency', 'Nicole Lewis'),
    after: 'Nicole Lewis: book $4.45-6.1M, 7 clients, asks $1.5M with 1 year guaranteed; offered.',
  });
  await step('continue dec 2008', { act: cont });

  // December 2008: events, vote, risk
  await step('inbox dec 2008', {
    path: '/inbox',
    act: ans([
      ['Miller Medical', 'A'],
      ['Madison Smith', 'A'],
    ]),
  });
  await step('december vote 2008', {
    path: '/partnership',
    before: 'Eight candidates, each "Practice need 0.00%". The partnership is overdrawn: admit nobody.',
    act: (p) => h.vote(p, [['Logan Thompson', 'Counsel']]),
  });
  await step('risk dec 2008', {
    path: '/risk',
    act: async (p) => {
      await p.getByRole('button', { name: 'Cooperate' }).first().click();
      await h.settle(p);
    },
    after: 'Bar complaint: cooperate. Insurance line "$33.9k a year ($11.3k a lawyer)".',
  });
  await step('continue jan 2009', { act: cont });

  // January to March 2009: the exodus
  await step('partnership jan 2009', {
    path: '/partnership',
    before: 'Year allocated -$3.95M while Finance shows +$4.21M. Three approaches, all likely to go.',
    act: (p) => h.counter(p, 'Samantha Thompson'),
  });
  await step('market approaches jan 2009', { path: '/market', act: (p) => h.counter(p, 'Logan Thompson', 'market') });
  await step('inbox jan 2009', { path: '/inbox', act: ans([['fallen out', 'A']]) });
  await step('finance jan 2009', { path: '/finance', after: '2008: fees $19.84M, profit $4.21M.' });
  await step('continue feb 2009', { act: cont });
  await step('inbox feb 2009', {
    path: '/inbox',
    act: ans([
      ['Schering-Plough', 'B'],
      ['audit', 'A'],
    ]),
  });
  await step('partnership feb 2009', { path: '/partnership', act: (p) => h.counter(p, 'Rebecca Evans') });
  await step('market feb 2009', { path: '/market', act: (p) => h.counter(p, 'Logan Thompson', 'market') });
  await step('risk feb 2009', { path: '/risk', after: 'Insurance renewed at +643%, never asked.' });
  await step('continue mar 2009', { act: cont, after: 'Critical: a group of partners has written; A, meet them.' });
  await step('inbox mar 2009', { path: '/inbox', act: ans([['Who gets the credit', 'A']]) });
  await step('partnership mar 2009', {
    path: '/partnership',
    act: async (p) => [await h.counter(p, 'Carlos Thompson'), await h.counter(p, 'Tyler Garcia')],
  });

  // April 2009 to December 2010: three months at a time. Between decisions the loop counters every
  // partner's approach (my standing choice from January 2009) and stops at the month named.
  const until = (label) => (p) => h.holidayUntil(p, SAVE, label, 3);
  await step('to sep 2009', { act: until('Sep 2009'), after: 'Every countered partner still "likely to go".' });
  await step('inbox sep 2009', {
    path: '/inbox',
    act: ans([
      ['goes to trial', 'B'],
      ['has an offer', 'A'],
    ]),
    after: 'Trial "at the Delaware Court of Chancery" with a jury consultant option.',
  });
  await step('pitch chrysler', {
    path: '/market',
    act: (p) => h.pitch(p, 'Chrysler', ['Nicole Lewis', 'James Taylor'], ['References', 'Track record']),
  });
  await step('to dec 2009', { act: until('Dec 2009') });
  await step('december 2009 election', {
    path: '/partnership',
    before: '"You lost the election" while still MP; the winner has resigned.',
    act: async (p) => {
      await h.vote(p, [
        ['Laura Rodriguez', 'Equity'],
        ['Adam King', 'Equity'],
        ['Jessica Miller', 'Equity'],
        ['James Taylor', 'Equity'],
      ]);
      const stay = p.getByRole('button', { name: 'Stay as a partner' });
      if (await stay.count()) await stay.click();
      await h.settle(p);
    },
  });
  await step('continue jan 2010', { act: cont });
  await step('inbox jan 2010', {
    path: '/inbox',
    act: ans([
      ['A win on', 'A'],
      ['systems upgraded', 'A'],
      ['fallen out', 'A'],
    ]),
  });
  await step('finance jan 2010', { path: '/finance', after: '2009: fees $26.85M, profit $4.44M: the best year.' });
  await step('to jun 2010', { act: until('Jun 2010') });
  await step('inbox jun 2010', { path: '/inbox', act: ans([['has resigned', 'A']]), after: 'Settlement offers listed, with no link.' });
  await step('to dec 2010', { act: until('Dec 2010') });
  await step('december 2010 vote', {
    path: '/partnership',
    act: (p) =>
      h.vote(p, [
        ['Jessica Miller', 'Equity'],
        ['James Taylor', 'Equity'],
      ]),
  });
  await step('stop overview dec 2010', { path: '', after: 'Stop. 38 lawyers (59), cash $10.8M ($16.3M), PEP 2009 $687k.' });
  await step('stop finance dec 2010', { path: '/finance' });
  await step('stop practices dec 2010', { path: '/practices' });
});
