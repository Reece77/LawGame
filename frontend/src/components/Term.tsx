// Ported from TST frontend/src/components/Term.tsx @ 9b677ec; changed: the glossary's entries
// carry their own match patterns, and <Glossed> finds them in any label or sentence; no
// breakdown tips (PT's Explain button does that).
import { Tooltip } from '@mantine/core';
import { useMemo, type ReactNode } from 'react';
import {
  GlossaryContext,
  compile,
  splitTerms,
  useGlossary,
  useTerms,
  type Compiled,
} from '../lib/glossary';

// PT-M30c sub-task 2: a term with its definition, shown where it appears. A Term opens on hover,
// on touch and on keyboard focus; in running text it is not a tab stop (the Glossary screen
// lists every term for the keyboard).

const TIP = {
  multiline: true,
  w: 320,
  withArrow: true,
  openDelay: 150,
  events: { hover: true, focus: true, touch: true },
} as const;

/** Loads the glossary once for every Term below it (the app root). */
export function GlossaryProvider({ children }: { children: ReactNode }) {
  const glossary = useGlossary();
  const terms = useMemo(() => compile(glossary.data ?? []), [glossary.data]);
  return <GlossaryContext.Provider value={terms}>{children}</GlossaryContext.Provider>;
}

function Tip({
  term,
  children,
  focusable,
}: {
  term: Compiled;
  children: ReactNode;
  focusable: boolean;
}) {
  return (
    <Tooltip
      label={
        <span>
          <b>{term.term}.</b> {term.text}
        </span>
      }
      {...TIP}
    >
      <span className="ptk-term" tabIndex={focusable ? 0 : undefined} data-term={term.id}>
        {children}
      </span>
    </Tooltip>
  );
}

/** A label with its glossary definition (`id` is its key in backend/data/glossary.yaml). */
export function Term({ id, children }: { id: string; children: ReactNode }) {
  const term = useTerms().find((t) => t.id === id);
  if (!term) return <>{children}</>;
  return (
    <Tip term={term} focusable>
      {children}
    </Tip>
  );
}

/** Text with each glossary term it names carrying its help (the first occurrence of each).
 * `prose`: running text, where terms are not tab stops. */
export function Glossed({ text, prose = false }: { text: string; prose?: boolean }) {
  const terms = useTerms();
  const pieces = useMemo(() => splitTerms(text, terms), [text, terms]);
  if (pieces.length === 1 && !pieces[0].term) return <>{text}</>;
  return (
    <>
      {pieces.map((p, i) =>
        p.term ? (
          <Tip key={i} term={p.term} focusable={!prose}>
            {p.text}
          </Tip>
        ) : (
          p.text
        ),
      )}
    </>
  );
}
