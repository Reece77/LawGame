// PT-M26: the Finance screen's funding panel, its queries and actions (ADR PT-0028). Every
// number is the API's.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type Funding = Schemas['FundingOut'];
export type FundingRule = Schemas['FundingRuleOut'];
export type PortfolioOffer = Schemas['PortfolioOfferOut'];
export type PortfolioDeal = Schemas['PortfolioOut'];
export type Facility = Schemas['FacilityOut'];

export const useFunding = (slug: string) =>
  useQuery({
    queryKey: ['funding', slug],
    queryFn: async (): Promise<Funding> =>
      unwrap(await api.GET('/api/saves/{slug}/finance/funding', { params: { path: { slug } } })),
  });

function useFundingAction<B>(slug: string, send: (body: B) => Promise<Funding>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: send,
    onSuccess: (data) => {
      client.setQueryData(['funding', slug], data);
      for (const key of ['game', 'inbox', 'finance', 'partnership', 'guidance']) {
        void client.invalidateQueries({ queryKey: [key, slug] });
      }
    },
  });
}

export const useSeekPortfolio = (slug: string) =>
  useFundingAction(slug, async (jurisdiction: string) =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/portfolio/seek', {
        params: { path: { slug } },
        body: { jurisdiction },
      }),
    ),
  );

export const useAnswerPortfolio = (slug: string) =>
  useFundingAction(slug, async (a: { id: number; accept: boolean }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/offers/{offer_id}/answer', {
        params: { path: { slug, offer_id: a.id } },
        body: { accept: a.accept },
      }),
    ),
  );

export const useOpenFacility = (slug: string) =>
  useFundingAction(slug, async () =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/facility', {
        params: { path: { slug } },
      }),
    ),
  );

export const useDrawAdvance = (slug: string) =>
  useFundingAction(slug, async (amount_cents: number) =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/facility/draw', {
        params: { path: { slug } },
        body: { amount_cents },
      }),
    ),
  );

export const useRepayAdvance = (slug: string) =>
  useFundingAction(slug, async (amount_cents: number) =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/facility/repay', {
        params: { path: { slug } },
        body: { amount_cents },
      }),
    ),
  );

export const useOpenArm = (slug: string) =>
  useFundingAction(slug, async (commitment_cents: number) =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/arm', {
        params: { path: { slug } },
        body: { commitment_cents },
      }),
    ),
  );

export const useCloseArm = (slug: string) =>
  useFundingAction(slug, async () =>
    unwrap(
      await api.POST('/api/saves/{slug}/finance/funding/arm/close', {
        params: { path: { slug } },
      }),
    ),
  );
