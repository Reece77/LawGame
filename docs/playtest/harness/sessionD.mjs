// PT-M30d session D, the modern era: the pt-2022 practice save (December 2022) to the end of the
// campaign. Generative AI and a fixed-fee product, outside capital (read why not), a verein put to
// both partnerships, risk and insurance, a retention conversation, delegation, then a year at a
// time to December 2034, timing every January turn, and the ending.
//
//   PTK_SAVE_DIR=<dir> node docs/playtest/harness/sessionD.mjs
//
// Output: docs/playtest/screens/D/ (journal.md lists each January turn's time).

import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import * as h from './lib.mjs';

const SAVE = process.env.PT_SAVE ?? 'pt1-modern';
execFileSync('uv', ['run', 'ptk', 'practice-save', 'pt-2022', '--name', SAVE], {
  cwd: join(h.REPO, 'backend'),
  stdio: 'inherit',
});
const cont = (page) => h.continueMonth(page);
const answerAll = async (page) => {
  const done = [];
  for (let i = 0; i < 20; i++) {
    const b = page.getByRole('button', { name: 'Choose A' });
    if (!(await b.count())) break;
    await b.first().click();
    await page.waitForTimeout(700);
    done.push('A');
  }
  return done;
};

await h.session('D', SAVE, async ({ page, step }) => {
  await step('overview dec 2022', { path: '', after: 'Cash $32.1M, 114 people, month 216 of 360.' });
  await step('technology dec 2022', { path: '/technology', after: 'Our adoption 0% in every era; market e-discovery 95%.' });
  await step('capital dec 2022', {
    path: '/capital',
    before: 'Convert London to an ABS or take a PE offer?',
    after: 'No London office; New York forbids outside ownership; no offers. The why is on screen.',
  });
  await step('continue jan 2023', { act: cont, after: 'January turn timed (3.2 s in the playtest).' });
  await step('inbox jan 2023', { path: '/inbox', act: answerAll });
  await step('pilot generative ai', {
    path: '/technology',
    act: async (p) => {
      await p.getByRole('row').filter({ hasText: 'Generative AI' }).getByRole('button', { name: 'Invest' }).click();
      await h.settle(p);
      await p.getByTestId('training-hours').fill('40');
      await p.getByTestId('set-training').click();
      await h.settle(p);
      await h.pick(p, 'Matter kind', 'Technology transaction (58% AI-exposed)');
      await p.getByTestId('launch-product').click();
      await h.settle(p);
      return p.getByTestId('products').innerText();
    },
    after: 'Pilot at $114k a month; training 40 h; product at the default price ("94% of standard fees").',
  });
  await step('mergers approach', {
    path: '/mergers',
    before: 'Targets say "merger or verein" for Withers Bergman; the form says "it does not merge".',
    act: async (p) => {
      await h.pick(p, 'Firm', 'Withers Bergman (New York)');
      const why = await p.getByTestId('targets').innerText();
      await p.getByTestId('approach-form').getByText('Verein', { exact: true }).click();
      await h.pick(p, 'Firm', 'Lopez Torres (New York)');
      await p.getByTestId('approach').click();
      await h.settle(p);
      await p.getByTestId('commission-diligence').click();
      await h.settle(p);
      return why.split('\n').filter((l) => l.includes('Withers Bergman:'));
    },
  });
  await step('risk jan 2023', { path: '/risk', after: '"No policy yet: the first month buys one."' });
  await step('conversation carlos roberts', {
    path: '/conversations',
    act: async (p) => {
      await p.getByRole('row').filter({ hasText: 'Carlos Roberts' }).getByRole('button', { name: 'Open' }).first().click();
      await h.settle(p);
      for (const moves of [['Listen', 'Recognise'], ['Counter comp', 'Offer guarantee'], ['Recognise']]) {
        for (const m of moves) await p.getByTestId('answer').getByText(m, { exact: true }).click();
        await p.getByTestId('give-answer').click();
        await h.settle(p);
      }
      await p.getByTestId('hold-talk').click();
      await h.settle(p);
    },
    after: 'STRONG, STRONG, WARM; no outcome shown.',
  });
  for (const m of ['feb', 'mar', 'apr']) {
    await step(`continue ${m} 2023`, { act: cont });
    await step(`inbox ${m} 2023`, { path: '/inbox', act: answerAll, shot: false });
  }
  await step('roll out and vote', {
    path: '/technology',
    act: async (p) => {
      await p.getByRole('row').filter({ hasText: 'Generative AI' }).getByRole('button', { name: 'Roll out' }).click();
      await h.settle(p);
      await h.go(p, `/game/${SAVE}/mergers`);
      await p.getByRole('button', { name: /Put to both partnerships/ }).click();
      await h.settle(p);
      return p.getByTestId('deal').innerText();
    },
    after: '"1-18 of 18 votes likely yes; 12.0 needed".',
  });
  await step('continue may 2023', { act: cont, after: 'Vote failed 4 for, 14 against.' });
  await step('inbox may 2023', { path: '/inbox' });
  await step('org appoint', { path: '/org', act: (p) => h.appointAll(p) });
  await step('automation give', { path: '/automation', act: (p) => h.giveAll(p), after: 'Only 4 areas stay AUTOMATED.' });
  for (let y = 2023; y <= 2034; y++) {
    await step(`to dec ${y}`, { act: (p) => h.holidayUntil(p, SAVE, `Dec ${y}`, 12), shot: false });
    await step(`partnership dec ${y}`, { path: '/partnership', shot: y % 3 === 1 || y === 2034 });
    await step(`january ${y + 1}`, { path: '', act: cont, shot: false });
  }
  await step('the ending', { path: '', after: 'No ending screen: "Campaign over" and a live What next.' });
  await step('history at the end', { path: '/history' });
  await step('technology at the end', { path: '/technology', after: 'Product: 0 matters in twelve years.' });
});
