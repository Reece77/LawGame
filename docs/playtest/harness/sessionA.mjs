// PT-M30d session A, founding: a new game (seed 42, BigLaw spin-out, Standard, tutorial on),
// January 2005 to June 2008, played through the screens with the decisions the playtest took.
//
//   PTK_SAVE_DIR=<dir> (the API's save folder) node docs/playtest/harness/sessionA.mjs
//
// New Game has no seed field, so the save is made as the pack says: `ptk new-game --seed 42`.
// Every decision below is a click a player makes; the journal records what each screen said
// before it. Output: docs/playtest/screens/A/ (journal.md and screenshots).

import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import * as h from './lib.mjs';

const SAVE = process.env.PT_SAVE ?? 'pt1-founding';
execFileSync(
  'uv',
  ['run', 'ptk', 'new-game', '--name', SAVE, '--seed', '42', '--tutorial'],
  { cwd: join(h.REPO, 'backend'), stdio: 'inherit' },
);

const cont = async (page) => h.continueMonth(page);
const hol = (months) => async (page) => h.holiday(page, { months });

await h.session('A', SAVE, async ({ page, step }) => {
  // January 2005
  await step('first look overview', {
    path: '',
    before: 'Before clicking anything: what are my first three moves?',
    after: 'Moves written down: hire an associate, staff a matter, pitch for work. Cash and month only; no lawyers, revenue or revolver.',
  });
  await step('first look inbox', { path: '/inbox', after: 'Inbox empty in month 1.' });
  await step('matters month 1', { path: '/matters', after: 'No named matters yet: nothing to staff.' });
  await step('clients', { path: '/clients' });
  await step('recruitment open search', {
    path: '/recruitment',
    before: 'No "lateral" channel; Recruiter reveals a Level field. Lead practice is M&A.',
    act: (p) => h.openSearch(p, { channel: 'Recruiter', level: 'Associate 3' }),
    after: 'Search open, 5 energy spent.',
  });
  await step('introduce at clark', {
    path: '/clients/714',
    before: 'No Pitch button on a client; Introduce is disabled until a Colleague is chosen.',
    act: async (p) => {
      await h.pick(p, 'Colleague for Corporate and M&A', 'Jennifer Thomas');
      await p.getByRole('button', { name: 'Introduce for Corporate and M&A' }).click();
      await p.waitForTimeout(1000);
    },
    after: 'Relationship 70 to 68 with no explanation.',
  });
  await step('org policies', { path: '/org', after: 'Left at defaults (follow the market).' });
  await step('continue to feb 2005', { act: cont });

  // February 2005
  await step('inbox feb 2005', {
    path: '/inbox',
    before: '7 RFPs (dated Jan), 4 candidates, stage 1, insurance.',
    act: (p) => h.answer(p, 'Getting to know Taylor Scott', 'A'),
  });
  await step('finance feb 2005', { path: '/finance', after: 'Cash 600k to 411k: costs 96k plus drawings 94k.' });
  await step('pitch lear and walgreen', {
    path: '/market',
    before: 'Claims have no help. Pitching the panel reviews closest to our two practices.',
    act: async (p) => {
      await h.pitch(p, 'Lear', ['Jennifer Thomas', 'Taylor Scott'], ['References', 'Continuity']);
      await h.pitch(p, 'Walgreen', ['Jennifer Thomas', 'Taylor Scott', 'Heather Garcia'], ['References', 'Continuity']);
    },
  });
  await step('interview and offer', {
    path: '/recruitment',
    act: async (p) => [
      await h.interview(p, 'Luis Martinez', { references: true }),
      await h.interview(p, 'Taylor Young', { references: true }),
      await h.offer(p, 'Taylor Young'),
    ],
    after: 'Energy 55 to 6; offer at the ask, hint LIKELY.',
  });
  await step('continue to mar 2005', { act: cont });

  // March 2005
  await step('inbox mar 2005', {
    path: '/inbox',
    before: 'Taylor Young declined. Mass torts work "moving" though we do not practise it.',
    act: (p) => h.answer(p, 'Mass torts and class actions (plaintiff) work is moving', 'B'),
  });
  await step('staff masco by hand', {
    path: '/matters/1',
    before: 'Default team: Jennifer 42 h, Justin 80 h; budget 427.5 h to Jun. Heather has 258 h free.',
    act: (p) => h.staff(p, [['Heather Garcia', 40]]),
    after: 'Heather on the team at 40 h a month.',
  });
  await step('continue to apr 2005', { act: cont });

  // April 2005
  await step('overview apr 2005', { path: '', after: 'Cash $49,994 and no warning.' });
  await step('finance disputes', {
    path: '/finance',
    act: async (p) => {
      for (let i = 0; i < 2; i += 1) {
        await p.getByRole('button', { name: 'Negotiate' }).first().click();
        await p.waitForTimeout(1200);
      }
    },
  });
  await step('inbox apr 2005', { path: '/inbox', act: (p) => h.answer(p, 'A new face at Masco', 'A') });
  await step('pitch fedex', {
    path: '/market',
    before: 'Lear and Walgreen lost with no reason; trying no claims.',
    act: (p) => h.pitch(p, 'FedEx', ['Jennifer Thomas', 'Taylor Scott', 'Justin Nelson'], []),
  });
  await step('offer luis martinez', { path: '/recruitment', act: (p) => h.offer(p, 'Luis Martinez', 155000) });
  await step('continue to may 2005', { act: cont });

  // May 2005
  await step('inbox may 2005', {
    path: '/inbox',
    after: 'Luis Martinez accepted AND resigned in April (Major bug).',
  });
  await step('luis person screen', { path: '/people/6', after: 'Nothing about his notice on the Person screen.' });
  await step('overview cash zero', { path: '', after: 'Cash $0.00; the revolver drew $101,785 (Finance only).' });
  await step('continue to jun 2005', { act: cont });

  // June 2005
  await step('inbox jun 2005', {
    path: '/inbox',
    act: async (p) => {
      await h.answer(p, 'A quiet month on the street', 'B');
      await h.answer(p, 'A client wants your systems upgraded', 'B');
      await h.answer(p, 'A vendor pitches review software', 'B');
    },
  });
  await step('pitch masco panel', {
    path: '/market',
    before: 'Masco (our client, new GC) opened a panel review; we are incumbent.',
    act: async (p) => {
      await h.pitch(p, 'Masco', ['Jennifer Thomas', 'Justin Nelson', 'Taylor Scott'], ['References', 'Track record', 'Continuity']);
      await h.pitch(p, 'Omnicom Group', ['Jennifer Thomas', 'Taylor Scott'], ['References']);
    },
  });
  await step('referral search', {
    path: '/recruitment',
    act: (p) => h.openSearch(p, { channel: 'Referral', level: 'Associate 2' }),
  });
  await step('holiday to sep 2005', { act: hol(3) });

  // September 2005
  await step('inbox sep 2005', { path: '/inbox', after: 'Heather Garcia resigned in July, no warning; Masco picked us.' });
  await step('offer madison campbell', {
    path: '/recruitment',
    act: async (p) => [await h.interview(p, 'Madison Campbell'), await h.offer(p, 'Madison Campbell', 150000)],
  });
  await step('continue to oct 2005', { act: cont });
  await step('matters oct 2005', {
    path: '/matters',
    before: 'Second matter (Sara Lee: Private M&A) default-staffed: compare with Masco.',
    after: 'Masco (hand-staffed) ran 526 h on 427.5 h, realisation 93.2%.',
  });
  await step('holiday to dec 2005', { act: hol(2) });

  // December 2005
  await step('finance dec 2005', { path: '/finance', after: 'Fees $2.86M, profit $1.84M, drawn $1.03M, lockup 115 days.' });
  await step('partnership dec 2005', { path: '/partnership', after: 'PEP explained; no pay decision offered.' });
  await step('continue to jan 2006', { act: cont });

  // January 2006
  await step('campus and recruiter searches', {
    path: '/recruitment',
    act: async (p) => {
      await h.openSearch(p, {});
      await h.openSearch(p, { role: 'Commercial litigator' });
      await h.openSearch(p, { role: 'Corporate and M&A lawyer', channel: 'Recruiter', level: 'Associate 3' });
    },
  });
  await step('continue to feb 2006', { act: cont });

  // February 2006
  await step('inbox feb 2006', {
    path: '/inbox',
    act: async (p) => {
      await h.answer(p, 'A headhunter is circling Justin Nelson', 'B');
      await h.answer(p, 'Another year for Taylor Scott', 'A');
      await h.answer(p, "The year's audit begins", 'A');
    },
  });
  await step('offer sofia hall', {
    path: '/recruitment',
    act: async (p) => [await h.interview(p, 'Sofia Hall'), await h.offer(p, 'Sofia Hall', 152000)],
  });
  await step('continue to mar 2006', { act: cont });
  await step('inbox mar 2006', {
    path: '/inbox',
    act: async (p) => {
      await h.answer(p, 'First-year pay moves to', 'A');
      await h.answer(p, 'Real estate work is moving', 'B');
    },
  });
  await step('holiday to jun 2006', { act: hol(3) });

  // June 2006
  await step('inbox jun 2006', { path: '/inbox', act: (p) => h.answer(p, 'Justin Nelson decides', 'A') });
  await step('summer associates', {
    path: '/recruitment',
    before: '22 summer associates, no practice column.',
    act: async (p) => [
      await h.interview(p, 'Jessica Thompson'),
      await h.interview(p, 'Luis Torres'),
      await h.interview(p, 'Emily Wright'),
    ],
  });
  await step('holiday stops for an approach', { act: hol(2) });

  // July 2006
  await step('counter for taylor', {
    path: '/partnership',
    before: 'Gibson Dunn offers Taylor $298,469 (he projects ~$973k here): likely to stay.',
    act: async (p) => {
      await p.getByRole('button', { name: 'Counter' }).click();
      await p.waitForTimeout(1500);
    },
    after: 'Countered at once: no amount or confirmation.',
  });
  await step('inbox jul 2006', {
    path: '/inbox',
    act: async (p) => {
      await h.answer(p, 'A client wants your systems upgraded', 'B');
      await h.answer(p, 'A vendor pitches review software', 'A');
    },
  });
  await step('holiday to aug 2006', { act: hol(1) });
  await step('campus offers', {
    path: '/recruitment',
    act: async (p) => [
      await h.offer(p, 'Jessica Thompson', 145000),
      await h.offer(p, 'Luis Torres', 145000),
      await h.offer(p, 'Emily Wright', 145000),
    ],
  });
  await step('holiday to sep 2006', { act: hol(1) });
  await step('holiday to dec 2006', { act: hol(3) });

  // December 2006
  await step('inbox dec 2006', { path: '/inbox', act: (p) => h.answer(p, 'Hall Bancorp has gone quiet', 'A') });
  await step('public m&a arrives', {
    path: '/matters/4',
    before: '$5.3M, 11,778 h over 7 months for a 4-lawyer firm; behind pace. Taylor has 222 h free.',
    act: (p) => h.staff(p, [['Taylor Scott', 150]]),
  });
  await step('lateral partner', {
    path: '/partnership',
    act: async (p) => {
      await h.pick(p, 'Practice', 'Corporate and M&A');
      await p.getByRole('button', { name: 'Engage a recruiter' }).click();
      await p.waitForTimeout(1500);
      await p.getByRole('button', { name: 'Diligence' }).click();
      await p.waitForTimeout(1500);
      await p.getByRole('button', { name: 'Offer the ask' }).click();
      await p.waitForTimeout(1500);
    },
    after: 'Caleb Cook: book $4.55-6.05M, asks $1.35M; offered.',
  });
  await step('associate searches', {
    path: '/recruitment',
    act: async (p) => {
      await h.openSearch(p, { channel: 'Recruiter', level: 'Associate 4' });
      await h.openSearch(p, { channel: 'Recruiter', level: 'Associate 2' });
    },
  });
  await step('finance dec 2006', { path: '/finance', after: 'Recruiting and lateral fees $668,400 this year.' });
  await step('continue to jan 2007', { act: cont });

  // January 2007
  await step('associate offers', {
    path: '/recruitment',
    act: async (p) => {
      const out = [];
      for (const [n, s] of [['Jordan Stewart', 196000], ['Emily Wright', 181000], ['Morgan Rivera', 150000]]) {
        out.push(await h.interview(p, n));
        out.push(await h.offer(p, n, s));
      }
      return out;
    },
  });
  await step('continue to feb 2007', { act: cont });
  await step('inbox feb 2007', { path: '/inbox', act: (p) => h.answer(p, "The year's audit begins", 'A') });
  await step('holiday to may 2007', { act: hol(3) });

  // May 2007
  await step('inbox may 2007', {
    path: '/inbox',
    before: 'Holiday answered "Public M&A is on the brink" itself.',
    act: async (p) => {
      await h.answer(p, 'Megan Murphy is unhappy', 'B');
      await h.answer(p, 'A headhunter is circling Justin Nelson', 'B');
    },
  });
  await step('overview may 2007', { path: '', after: 'What next: only RFPs, while the critical deal is overdue.' });
  await step('default staffing on the deal', {
    path: '/matters/4',
    act: async (p) => {
      await p.getByRole('button', { name: 'Default staffing' }).click();
      await h.settle(p);
    },
    after: 'Default staffing took Justin, Sofia and Taylor off and cut the lead to 1 h.',
  });
  await step('restaff the deal', {
    path: '/matters/4',
    act: (p) =>
      h.staff(p, [
        ['Caleb Cook', 150],
        ['Justin Nelson', 180],
        ['Sofia Hall', 180],
        ['Taylor Scott', 150],
        ['Jennifer Thomas', 120],
      ]),
  });
  await step('holiday to aug 2007', { act: hol(3) });

  // August 2007
  await step('inbox aug 2007', {
    path: '/inbox',
    act: async (p) => {
      await h.answer(p, 'A vendor pitches review software', 'A');
      await h.answer(p, 'A client wants your systems upgraded', 'A');
      await h.answer(p, 'Carlos Stewart wants more from', 'A');
    },
  });
  await step('person inherited justin', { path: '/people/3', after: 'No morale, pay or current matters.' });
  await step('people aug 2007', { path: '/people' });
  await step('holiday stops nov 2007', { act: hol(4) });

  // November 2007
  await step('inbox nov 2007', { path: '/inbox', act: (p) => h.answer(p, 'Clark Technologies instructs you on', 'A') });
  await step('counter for caleb', {
    path: '/partnership',
    before: 'Cravath offers Caleb $268,194 (he is on $1.35M): likely to go.',
    act: async (p) => {
      await p.getByRole('button', { name: 'Counter' }).click();
      await p.waitForTimeout(1500);
    },
  });
  await step('matters nov 2007', { path: '/matters', after: 'Debt offering starved; Clark review at 1 h.' });
  await step('staff debt offering', { path: '/matters/7', act: (p) => h.staff(p, [['Luis Torres', 160], ['Caleb Cook', 100], ['Caleb Cook', 70]]) });
  await step('staff clark review', { path: '/matters/8', act: (p) => h.staff(p, [['Emily Wright', 160], ['Taylor Scott', 140], ['Taylor Scott', 70]]) });
  await step('holiday to dec 2007', { act: hol(1) });

  // December 2007
  await step('finance dec 2007', { path: '/finance' });
  await step('partnership dec 2007', { path: '/partnership', after: 'Caleb left for Cravath.' });
  await step('continue to jan 2008', { act: cont });

  // January 2008 to June 2008
  await step('inbox jan 2008', { path: '/inbox', act: (p) => h.answer(p, 'A win on Masco', 'A') });
  await step('staff masco public m&a', { path: '/matters/9', act: (p) => h.staff(p, [['Luis Torres', 150]]) });
  await step('holiday to apr 2008', { act: hol(3) });
  await step('finance forecast', { path: '/finance', before: 'Covenant forecast: breaks in 6 months.' });
  await step('capital call', {
    path: '/partnership',
    act: async (p) => {
      await p.getByRole('textbox', { name: 'Capital call ($)' }).fill('610000');
      await p.getByRole('button', { name: 'Call capital' }).click();
      await p.waitForTimeout(2000);
    },
    after: 'No feedback; next month the vote failed 1-1.',
  });
  await step('litigator search', {
    path: '/recruitment',
    act: (p) => h.openSearch(p, { role: 'Commercial litigator', channel: 'Recruiter', level: 'Associate 3' }),
  });
  await step('lateral litigator', {
    path: '/partnership',
    act: async (p) => {
      await h.pick(p, 'Practice', 'Commercial litigation');
      await p.getByRole('button', { name: 'Engage a recruiter' }).click();
      await p.waitForTimeout(1500);
      await p.getByRole('button', { name: 'Diligence' }).click();
      await p.waitForTimeout(1500);
      await p.getByRole('button', { name: 'Offer the ask' }).click();
      await p.waitForTimeout(1500);
    },
  });
  await step('holiday to jun 2008', { act: hol(2) });
  await step('inbox jun 2008', { path: '/inbox' });
  await step('stop overview jun 2008', { path: '', after: 'Stop. 7 lawyers; 2007 revenue $7.07M; PEP last year $1.45M.' });
  await step('stop finance jun 2008', { path: '/finance' });
  await step('stop partnership jun 2008', { path: '/partnership' });
});
