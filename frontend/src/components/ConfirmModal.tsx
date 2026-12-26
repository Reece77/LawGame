import { Alert, Button, Group, Modal, Stack } from '@mantine/core';
import type { ReactNode } from 'react';

// PT-M30f (issue 70, A-11, A-12, C-2, D-2): an action with lasting terms states them and asks
// first. The body is the API's preview; a refusal shows here and leaves nothing to confirm.
export function ConfirmModal(props: {
  opened: boolean;
  title: string;
  confirm: string;
  onConfirm: () => void;
  onClose: () => void;
  pending?: boolean;
  /** Why it can't be done, from the preview (or the action itself). */
  refusal?: string | null;
  /** The preview has answered: until then there is nothing to agree to. */
  ready: boolean;
  testId: string;
  children: ReactNode;
}) {
  return (
    <Modal opened={props.opened} onClose={props.onClose} title={props.title} size="md">
      <Stack gap="sm" data-testid={props.testId}>
        {props.children}
        {props.refusal && (
          <Alert color="red" title="This can't be done now" data-testid={`${props.testId}-refusal`}>
            {props.refusal}
          </Alert>
        )}
        <Group justify="end">
          <Button variant="default" onClick={props.onClose}>
            Cancel
          </Button>
          <Button
            onClick={props.onConfirm}
            loading={props.pending}
            disabled={!props.ready || Boolean(props.refusal)}
            data-testid={`${props.testId}-confirm`}
          >
            {props.confirm}
          </Button>
        </Group>
      </Stack>
    </Modal>
  );
}
