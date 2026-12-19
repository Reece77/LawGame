import { Alert, Stack, Title } from '@mantine/core';

// PT-M30c: what the Founder and Family screens show once the founding partner has left the
// firm (`isFounderGone` in lib/founderGone.ts tells the case from any other error).

/** The screen's title and why it is empty, with what it shows while the founder is at the firm. */
export function FounderGone({ title, shows }: { title: string; shows: string }) {
  return (
    <Stack>
      <Title order={2}>{title}</Title>
      <Alert title="The founding partner has left the firm" data-testid="founder-gone">
        {shows} There is no one to show now: the firm carries on under its partners.
      </Alert>
    </Stack>
  );
}
