// PT-M30c sub-task 3: keyboard navigation. `g` then a letter opens a main screen; `?` lists them.
// Keys typed into a field, a select or an editable area are never taken.
import { useEffect, useRef } from 'react';

export const SHORTCUTS: { key: string; screen: string; label: string }[] = [
  { key: 'o', screen: '', label: 'Overview' },
  { key: 'i', screen: 'inbox', label: 'Inbox' },
  { key: 'p', screen: 'people', label: 'People' },
  { key: 'm', screen: 'matters', label: 'Matters' },
  { key: 'c', screen: 'clients', label: 'Clients' },
  { key: 'r', screen: 'recruitment', label: 'Recruitment' },
  { key: 'f', screen: 'finance', label: 'Finance' },
  { key: 'k', screen: 'market', label: 'Market' },
  { key: 't', screen: 'partnership', label: 'Partnership' },
  { key: 'h', screen: 'history', label: 'History' },
  { key: 'l', screen: 'glossary', label: 'Glossary' },
];

function typing(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target.isContentEditable;
}

/** Calls `go(screen)` for `g` then a shortcut's key (within 1.5 s), and `help()` for `?`. */
export function useShortcuts(go: (screen: string) => void, help: () => void): void {
  const pending = useRef(0);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey || typing(e.target)) return;
      if (e.key === '?') {
        help();
        return;
      }
      if (e.key === 'g') {
        pending.current = e.timeStamp;
        return;
      }
      if (pending.current && e.timeStamp - pending.current < 1500) {
        const hit = SHORTCUTS.find((s) => s.key === e.key);
        pending.current = 0;
        if (hit) {
          e.preventDefault();
          go(hit.screen);
        }
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [go, help]);
}
