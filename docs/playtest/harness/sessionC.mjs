// PT-M30d session C, going abroad: a copy of the pt-2008 practice save (June 2008) to December 2017.
// London in January 2009, Hong Kong in January 2011, Dubai (DIFC) in January 2012, every seat filled
// and the routine delegated in January 2014, then a year at a time, reading Finance's currencies
// in July and October 2016 and judging each office in December 2017.
//
//   PTK_SAVE_DIR=<dir> node docs/playtest/harness/sessionC.mjs
//
// The loop between decisions (h.holidayUntil) answers critical events with A and counters every
// partner's approach: Session C is about offices, and Session B played those choices by hand.
// Output: docs/playtest/screens/C/.

import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import * as h from './lib.mjs';

const SAVE = process.env.PT_SAVE ?? 'pt1-abroad';
execFileSync('uv', ['run', 'ptk', 'practice-save', 'pt-2008', '--name', SAVE], {
  cwd: join(h.REPO, 'backend'),
  stdio: 'inherit',
});
const until = (label, step = 3) => (page) => h.holidayUntil(page, SAVE, label, step);

await h.session('C', SAVE, async ({ page, step }) => {
  await step('offices rules jun 2008', {
    path: '/offices',
    before: 'Read the rules first: cities, jurisdictions, presence and limits.',
    after: 'London: England and Wales, GBP, Full practice; market 60%, rates 100%, pay 85%, rent $5k a seat.',
  });
  await step('to jan 2009', { act: until('Jan 2009') });
  await step('open london', {
    path: '/offices',
    before: 'Team lift from Lovells, Corporate and M&A, 10 seats, 2 partners and 4 associates (the defaults). No cost preview.',
    act: (p) => h.openOffice(p, { city: 'London', how: 'Team lift', practice: 'Corporate and M&A', from: 'Lovells' }),
    after: '6 lawyers, rent $39.7k a month, lease 120 months, lease liabilities $4.77M.',
  });
  await step('to may 2009', { act: until('May 2009', 1) });
  await step('offices may 2009', { path: '/offices', after: 'London: 3 clients after 4 months; no fees yet.' });
  await step('to jan 2011', { act: until('Jan 2011') });
  await step('offices jan 2011', { path: '/offices', after: 'London: 4 lawyers, 3 clients, 12-month profit $1M.' });
  await step('open hong kong', {
    path: '/offices',
    before: 'Full practice (no limits), team lift from Mayer Brown JSM, Corporate and M&A.',
    act: (p) =>
      h.openOffice(p, { city: 'Hong Kong', presence: 'Full practice', how: 'Team lift', practice: 'Corporate and M&A', from: 'Mayer Brown JSM' }),
  });
  await step('to jan 2012', { act: until('Jan 2012') });
  await step('inbox jan 2012', {
    path: '/inbox',
    before: 'Looking for a refused PRC-law instruction: no screen lets me take one on.',
    after: 'No "instructions refused" line in 2011.',
  });
  await step('open dubai difc', {
    path: '/offices',
    before: 'DIFC: Licensed firm only (3 months to grant, $30k); the Presence select disappears.',
    act: (p) => h.openOffice(p, { city: 'Dubai', jurisdiction: 'DIFC', how: 'Team lift', practice: 'International arbitration', from: 'Al Tamimi' }),
  });
  await step('to jan 2014', { act: until('Jan 2014') });
  await step('offices jan 2014', { path: '/offices' });
  await step('automation jan 2014', {
    path: '/automation',
    before: 'Delegate to the executive committee: "opens at stage 3"; we are at stage 2.',
  });
  await step('org appoint seats', { path: '/org', act: (p) => h.appointAll(p), after: 'Nine seats filled, most "weak fit".' });
  await step('automation give', { path: '/automation', act: (p) => h.giveAll(p) });
  await step('to jul 2016', { act: until('Jul 2016', 12) });
  await step('finance jul 2016', { path: '/finance', after: 'GBP $1.4197, -8.9% on a year: the referendum fall not yet shown.' });
  await step('to oct 2016', { act: until('Oct 2016') });
  await step('finance oct 2016', { path: '/finance', after: 'GBP $1.3140, -14.3% on a year.' });
  await step('to dec 2017', { act: until('Dec 2017', 12) });
  await step('judge offices dec 2017', {
    path: '/offices',
    after:
      'London: 1 lawyer, 3 clients, profit -$238k. Hong Kong: 1 lawyer, 7 clients, fees $40.2M, profit $33.5M. Dubai: 2 lawyers, 6 clients, profit $467k.',
  });
  await step('partnership dec 2017', { path: '/partnership', after: 'PEP $5.96M = RPL $4.96M x 75.6% x 1.59; realisation 264.28%.' });
  await step('overview dec 2017', { path: '', after: '8 people on the books; cash $19.3M.' });
});
