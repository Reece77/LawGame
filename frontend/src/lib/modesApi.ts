// PT-M29: challenges, the challenge rankings, a save's mode and the tutorial. Every number and
// every tick is the API's; the tutorial changes no result.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type Challenge = Schemas['ChallengeOut'];
export type ChallengeRanking = Schemas['ChallengeRankingOut'];
export type RankingRow = Schemas['RankingRowOut'];
export type Mode = Schemas['ModeOut'];
export type Tutorial = Schemas['TutorialOut'];
export type TutorialStep = Schemas['TutorialStepOut'];

export const useChallenges = () =>
  useQuery({
    queryKey: ['challenges'],
    queryFn: async () => unwrap(await api.GET('/api/challenges')),
  });

export const useChallengeRankings = () =>
  useQuery({
    queryKey: ['challenge-rankings'],
    queryFn: async () => unwrap(await api.GET('/api/challenge-rankings')),
  });

export const useMode = (slug: string) =>
  useQuery({
    queryKey: ['mode', slug],
    queryFn: async () =>
      unwrap(await api.GET('/api/saves/{slug}/mode', { params: { path: { slug } } })),
  });

export const useTutorial = (slug: string) =>
  useQuery({
    queryKey: ['tutorial', slug],
    queryFn: async () =>
      unwrap(await api.GET('/api/saves/{slug}/tutorial', { params: { path: { slug } } })),
  });

function useTutorialWrite<B = undefined>(slug: string, send: (body: B) => Promise<Tutorial>) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: send,
    onSuccess: (data) => client.setQueryData(['tutorial', slug], data),
  });
}

export const useSetTutorial = (slug: string) =>
  useTutorialWrite(slug, async (on: boolean) =>
    unwrap(
      await api.POST('/api/saves/{slug}/tutorial', {
        params: { path: { slug } },
        body: { on },
      }),
    ),
  );

export const useSkipTutorial = (slug: string) =>
  useTutorialWrite(slug, async () =>
    unwrap(await api.POST('/api/saves/{slug}/tutorial/skip', { params: { path: { slug } } })),
  );
