// PT-M30c sub-task 2: the glossary (backend/data/glossary.yaml, served at /api/glossary) and the
// matching that finds its terms in a label or a sentence. Help text only: no game value.
import { useQuery } from '@tanstack/react-query';
import { createContext, useContext } from 'react';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type GlossaryTerm = Schemas['GlossaryTermOut'];

export const useGlossary = () =>
  useQuery({
    queryKey: ['glossary'],
    queryFn: async () => unwrap(await api.GET('/api/glossary')),
    staleTime: Infinity,
  });

export interface Compiled {
  id: string;
  term: string;
  text: string;
  patterns: RegExp[];
}

export function compile(terms: GlossaryTerm[]): Compiled[] {
  return terms.map((t) => ({
    id: t.id,
    term: t.term,
    text: t.text,
    patterns: t.match.map((p) => new RegExp(p)),
  }));
}

export interface Piece {
  text: string;
  term?: Compiled;
}

/** `text` cut into pieces: the first occurrence of each glossary term found, and the text
 * between. Overlapping matches keep the earlier (then the longer) one. */
export function splitTerms(text: string, terms: Compiled[]): Piece[] {
  const found: { start: number; end: number; term: Compiled }[] = [];
  for (const term of terms) {
    let best: { start: number; end: number } | null = null;
    for (const re of term.patterns) {
      const m = re.exec(text);
      if (m && m[0].length > 0 && (best === null || m.index < best.start))
        best = { start: m.index, end: m.index + m[0].length };
    }
    if (best) found.push({ ...best, term });
  }
  found.sort((a, b) => a.start - b.start || b.end - a.end);
  const pieces: Piece[] = [];
  let at = 0;
  for (const f of found) {
    if (f.start < at) continue; // overlaps a term already taken
    if (f.start > at) pieces.push({ text: text.slice(at, f.start) });
    pieces.push({ text: text.slice(f.start, f.end), term: f.term });
    at = f.end;
  }
  if (at < text.length) pieces.push({ text: text.slice(at) });
  return pieces;
}

/** The compiled glossary for every Term below the app root (components/Term.tsx). */
export const GlossaryContext = createContext<Compiled[]>([]);

export function useTerms(): Compiled[] {
  return useContext(GlossaryContext);
}
