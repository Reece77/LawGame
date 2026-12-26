// PT-M30f: read-only views of the firm's summary, the campaign's ending, this month's energy,
// and what an action will cost and do before it is taken. Every number is the API's.
import { keepPreviousData, useQuery } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type FirmSummary = Schemas['FirmSummaryOut'];
export type Ending = Schemas['EndingOut'];
export type Energy = Schemas['EnergyOut'];
export type VoteForecast = Schemas['VoteForecastOut'];
export type TermsPreview = Schemas['MergerTermsPreviewOut'];
export type OfficePreview = Schemas['OfficePreviewOut'];
export type OpenOfficeBody = Schemas['OpenOfficeIn'];
export type MergerTermsBody = Schemas['MergerTermsIn'];

export const useFirmSummary = (slug: string) =>
  useQuery({
    queryKey: ['summary', slug],
    queryFn: async () =>
      unwrap(await api.GET('/api/saves/{slug}/summary', { params: { path: { slug } } })),
  });

export const useEnding = (slug: string) =>
  useQuery({
    queryKey: ['ending', slug],
    queryFn: async () =>
      unwrap(await api.GET('/api/saves/{slug}/ending', { params: { path: { slug } } })),
  });

/** Refetched after every write (main.tsx): any action may spend energy. */
export const useEnergy = (slug: string) =>
  useQuery({
    queryKey: ['energy', slug],
    queryFn: async () =>
      unwrap(await api.GET('/api/saves/{slug}/energy', { params: { path: { slug } } })),
  });

/** " (8 energy)" for a button's label; nothing for a free action or before the costs load. */
export function energyNote(energy: Energy | undefined, action: string): string {
  const cost = energy?.costs[action] ?? 0;
  return cost > 0 ? ` (${cost} energy)` : '';
}

export const useCapitalCallPreview = (slug: string, amountCents: number, enabled: boolean) =>
  useQuery({
    queryKey: ['partnership', slug, 'capital-call-preview', amountCents],
    enabled: enabled && amountCents > 0,
    queryFn: async () =>
      unwrap(
        await api.GET('/api/saves/{slug}/partnership/capital-call-preview', {
          params: { path: { slug }, query: { amount_cents: amountCents } },
        }),
      ),
  });

export const useCounterPreview = (
  slug: string,
  approachId: number | null,
  compCents: number,
  guaranteeYears: number,
) =>
  useQuery({
    queryKey: ['partnership', slug, 'counter-preview', approachId, compCents, guaranteeYears],
    enabled: approachId !== null,
    placeholderData: keepPreviousData,
    queryFn: async () =>
      unwrap(
        await api.GET('/api/saves/{slug}/partnership/approaches/{approach_id}/counter-preview', {
          params: {
            path: { slug, approach_id: approachId ?? 0 },
            query: { comp_cents: compCents, guarantee_years: guaranteeYears },
          },
        }),
      ),
  });

export const useOfficePreview = (slug: string, body: OpenOfficeBody | null) =>
  useQuery({
    queryKey: ['offices', slug, 'preview', body],
    enabled: body !== null,
    queryFn: async () =>
      unwrap(
        await api.POST('/api/saves/{slug}/offices/preview', {
          params: { path: { slug } },
          body: body as OpenOfficeBody, // enabled only with a body
        }),
      ),
  });

export const useTermsPreview = (slug: string, dealId: number, body: MergerTermsBody) =>
  useQuery({
    queryKey: ['mergers', slug, 'terms-preview', dealId, body],
    placeholderData: keepPreviousData,
    queryFn: async () =>
      unwrap(
        await api.POST('/api/saves/{slug}/mergers/{deal_id}/terms-preview', {
          params: { path: { slug, deal_id: dealId } },
          body,
        }),
      ),
  });
