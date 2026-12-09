// PT-M24: the Capital screen's queries and actions (ADR PT-0026). Every number is the API's.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type Capital = Schemas['CapitalScreenOut'];
export type CapitalEntity = Schemas['CapitalEntityOut'];
export type CapitalHolder = Schemas['CapitalHolderOut'];
export type CapitalInvestor = Schemas['CapitalInvestorOut'];
export type CapitalOffer = Schemas['CapitalOfferOut'];
export type CapitalOption = Schemas['CapitalOptionOut'];
export type CapitalEarnOut = Schemas['CapitalEarnOutOut'];
export type ListedFirm = Schemas['CapitalListedFirmOut'];
export type CapitalNews = Schemas['CapitalNewsOut'];

export const useCapital = (slug: string) =>
  useQuery({
    queryKey: ['capital', slug],
    queryFn: async (): Promise<Capital> =>
      unwrap(await api.GET('/api/saves/{slug}/capital', { params: { path: { slug } } })),
  });

function useCapitalAction<B>(slug: string, send: (body: B) => Promise<Capital>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: send,
    onSuccess: (data) => {
      client.setQueryData(['capital', slug], data);
      for (const key of ['game', 'inbox', 'finance', 'partnership', 'guidance']) {
        void client.invalidateQueries({ queryKey: [key, slug] });
      }
    },
  });
}

export const useProposeConversion = (slug: string) =>
  useCapitalAction(slug, async (body: { route: 'abs' | 'company' | 'mso'; bar: string }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/capital/convert', { params: { path: { slug } }, body }),
    ),
  );

export const useAnswerOffer = (slug: string) =>
  useCapitalAction(slug, async (a: { id: number; accept: boolean }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/capital/offers/{offer_id}/answer', {
        params: { path: { slug, offer_id: a.id } },
        body: { accept: a.accept },
      }),
    ),
  );

export const useListShares = (slug: string) =>
  useCapitalAction(slug, async (a: { id: number; float_bp: number }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/capital/entities/{entity_id}/list', {
        params: { path: { slug, entity_id: a.id } },
        body: { float_bp: a.float_bp },
      }),
    ),
  );

export const usePlaceShares = (slug: string) =>
  useCapitalAction(slug, async (a: { id: number; share_bp: number }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/capital/entities/{entity_id}/place', {
        params: { path: { slug, entity_id: a.id } },
        body: { share_bp: a.share_bp },
      }),
    ),
  );
