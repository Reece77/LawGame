// PT-M28: the Conversation screen's queries and actions (ADR PT-0029). Every word and reaction
// is the API's; the screen sends only the moves the player picked.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type Schemas } from '../api/client';
import { unwrap } from './api';

export type Talks = Schemas['TalksOut'];
export type TalkSubject = Schemas['TalkSubjectOut'];
export type HeldTalk = Schemas['HeldTalkOut'];
export type TalkPreview = Schemas['TalkPreviewOut'];

export type TalkKey = { kind: string; subject_id: number };

export const useTalks = (slug: string) =>
  useQuery({
    queryKey: ['talks', slug],
    queryFn: async (): Promise<Talks> =>
      unwrap(await api.GET('/api/saves/{slug}/talks', { params: { path: { slug } } })),
  });

export const useTalkPreview = (slug: string, talk: TalkKey | null, rounds: string[][]) =>
  useQuery({
    queryKey: ['talks', slug, 'preview', talk?.kind, talk?.subject_id, rounds],
    enabled: talk !== null,
    queryFn: async (): Promise<TalkPreview> => {
      if (talk === null) throw new Error('no conversation open');
      return unwrap(
        await api.POST('/api/saves/{slug}/talks/preview', {
          params: { path: { slug } },
          body: { kind: talk.kind, subject_id: talk.subject_id, rounds },
        }),
      );
    },
  });

export const useHoldTalk = (slug: string) => {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async (b: TalkKey & { rounds: string[][] }): Promise<Talks> =>
      unwrap(
        await api.POST('/api/saves/{slug}/talks/hold', { params: { path: { slug } }, body: b }),
      ),
    onSuccess: (data) => {
      client.setQueryData(['talks', slug], data);
      for (const key of ['game', 'inbox', 'market', 'partnership', 'mergers']) {
        void client.invalidateQueries({ queryKey: [key, slug] });
      }
    },
  });
};

export const useClassifyAnswer = (slug: string) =>
  useMutation({
    mutationFn: async (b: TalkKey & { rounds: string[][]; text: string }) =>
      unwrap(
        await api.POST('/api/saves/{slug}/talks/classify', {
          params: { path: { slug } },
          body: b,
        }),
      ),
  });
