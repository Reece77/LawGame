// PT-M30: the Alumni screen's queries and actions (ADR PT-0031). Every number is the API's.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type Careers = Schemas['CareersOut'];
export type Alum = Schemas['AlumOut'];
export type Referral = Schemas['ReferralOut'];
export type Secondment = Schemas['SecondmentOut'];
export type GovPost = Schemas['PostOut'];
export type Appointment = Schemas['AppointmentOut'];

export const useCareers = (slug: string) =>
  useQuery({
    queryKey: ['careers', slug],
    queryFn: async (): Promise<Careers> =>
      unwrap(await api.GET('/api/saves/{slug}/careers', { params: { path: { slug } } })),
  });

function useCareersAction<B>(slug: string, send: (body: B) => Promise<Careers>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: send,
    onSuccess: (data) => {
      client.setQueryData(['careers', slug], data);
      for (const key of ['game', 'inbox', 'finance', 'people', 'founder', 'client']) {
        void client.invalidateQueries({ queryKey: [key, slug] });
      }
    },
  });
}

export const useStartProgramme = (slug: string) =>
  useCareersAction(slug, async () =>
    unwrap(await api.POST('/api/saves/{slug}/careers/programme', { params: { path: { slug } } })),
  );

export const useStopProgramme = (slug: string) =>
  useCareersAction(slug, async () =>
    unwrap(
      await api.POST('/api/saves/{slug}/careers/programme/stop', { params: { path: { slug } } }),
    ),
  );

export const useSecondAssociate = (slug: string) =>
  useCareersAction(slug, async (body: { person_id: number; client_id: number; months: number }) =>
    unwrap(
      await api.POST('/api/saves/{slug}/careers/secondments', {
        params: { path: { slug } },
        body,
      }),
    ),
  );

export const useRecallSecondee = (slug: string) =>
  useCareersAction(slug, async (secondmentId: number) =>
    unwrap(
      await api.POST('/api/saves/{slug}/careers/secondments/{secondment_id}/recall', {
        params: { path: { slug, secondment_id: secondmentId } },
      }),
    ),
  );

export const useAnswerBenchOffer = (slug: string) =>
  useCareersAction(slug, async (body: { offerId: number; accept: boolean }) =>
    unwrap(
      body.accept
        ? await api.POST('/api/saves/{slug}/careers/bench-offers/{offer_id}/accept', {
            params: { path: { slug, offer_id: body.offerId } },
          })
        : await api.POST('/api/saves/{slug}/careers/bench-offers/{offer_id}/decline', {
            params: { path: { slug, offer_id: body.offerId } },
          }),
    ),
  );
