// PT-M30c: once the founding partner has left the firm (retired, appointed to the bench,
// succeeded), the founder's own screens have no one to show: the API answers 404 "the firm has
// no player partner". The screens say so plainly instead of an error or a spinner.
import { ApiError } from './api';

/** True when the API refused because the firm no longer has a player partner. */
export function isFounderGone(error: Error | null): boolean {
  return (
    error instanceof ApiError &&
    error.code === 'not_found' &&
    /no player partner/i.test(error.message)
  );
}
