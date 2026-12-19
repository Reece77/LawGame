// Ported from TST frontend/src/components/Term.tsx @ 9b677ec; changed: the glossary's entries
// carry their own match patterns, and <Glossed> finds them in any label or sentence; no
// breakdown tips (PT's Explain button does that); one shared tooltip, not one per term.
import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import {
  GlossaryContext,
  compile,
  splitTerms,
  useGlossary,
  useTerms,
  type Compiled,
} from '../lib/glossary';

// PT-M30c sub-task 2: a term with its definition, shown where it appears. A term opens on hover,
// on touch and on keyboard focus; in running text it is not a tab stop (the Glossary screen
// lists every term for the keyboard). A term is a plain marked span: one tooltip for the whole
// app follows the term under the pointer or the focus (event delegation), so a table of a
// hundred glossed rows mounts no tooltip of its own (a Mantine Tooltip per term cost about
// half a second on the 2034 save's larger screens).

const TIP_ID = 'ptk-term-tip';
const TIP_WIDTH = 320;

type Open = { term: Compiled; el: HTMLElement; rect: DOMRect };

function termAt(target: EventTarget | null): HTMLElement | null {
  return target instanceof Element ? target.closest<HTMLElement>('[data-term]') : null;
}

/** The one tooltip: the definition of the term under the pointer or the focus. */
function TermTip({ terms }: { terms: Compiled[] }) {
  const [open, setOpen] = useState<Open | null>(null);
  useEffect(() => {
    const show = (e: Event) => {
      const el = termAt(e.target);
      const term = el && terms.find((t) => t.id === el.dataset.term);
      if (el && term) setOpen({ term, el, rect: el.getBoundingClientRect() });
    };
    const hide = (e: Event) => {
      const from = termAt(e.target);
      const to = termAt((e as FocusEvent | MouseEvent).relatedTarget);
      if (from && from !== to) setOpen(null);
    };
    const close = () => setOpen(null);
    // follow the term when the page scrolls under it
    const follow = () =>
      setOpen((o) => (o && o.el.isConnected ? { ...o, rect: o.el.getBoundingClientRect() } : null));
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') close();
    };
    document.addEventListener('mouseover', show);
    document.addEventListener('focusin', show);
    document.addEventListener('touchstart', show, { passive: true });
    document.addEventListener('mouseout', hide);
    document.addEventListener('focusout', hide);
    document.addEventListener('keydown', key);
    window.addEventListener('scroll', follow, true);
    return () => {
      document.removeEventListener('mouseover', show);
      document.removeEventListener('focusin', show);
      document.removeEventListener('touchstart', show);
      document.removeEventListener('mouseout', hide);
      document.removeEventListener('focusout', hide);
      document.removeEventListener('keydown', key);
      window.removeEventListener('scroll', follow, true);
    };
  }, [terms]);
  if (!open) return null;
  const { term, rect } = open;
  const left = Math.max(8, Math.min(rect.left, window.innerWidth - TIP_WIDTH - 8));
  const below = rect.bottom + 6 + 120 < window.innerHeight;
  return createPortal(
    <div
      id={TIP_ID}
      role="tooltip"
      className="ptk-term-tip"
      data-testid="term-tip"
      style={{
        left,
        width: TIP_WIDTH,
        ...(below ? { top: rect.bottom + 6 } : { bottom: window.innerHeight - rect.top + 6 }),
      }}
    >
      <b>{term.term}.</b> {term.text}
    </div>,
    document.body,
  );
}

/** Loads the glossary once for every Term below it (the app root), and shows their tooltip. */
export function GlossaryProvider({ children }: { children: ReactNode }) {
  const glossary = useGlossary();
  const terms = useMemo(() => compile(glossary.data ?? []), [glossary.data]);
  return (
    <GlossaryContext.Provider value={terms}>
      {children}
      <TermTip terms={terms} />
    </GlossaryContext.Provider>
  );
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
    <span
      className="ptk-term"
      tabIndex={focusable ? 0 : undefined}
      data-term={term.id}
      aria-describedby={TIP_ID}
    >
      {children}
    </span>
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
