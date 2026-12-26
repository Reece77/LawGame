import { Card, Table, Text, Title } from '@mantine/core';
import { formatMoneyWhole } from '../core/lib/format';
import type { ProfitSplit as Split } from '../lib/api';
import { Glossed } from './Term';

// PT-M30e (playtest B-4): last year's one profit and where it went, the same on Finance and
// Partnership. The engine owns every number; this only lists them.
export function ProfitSplit({ split }: { split: Split | null | undefined }) {
  if (!split) return null;
  const rows: [string, number][] = [
    ['Profit in the profit and loss account', split.profit_cents],
    ['Less: growth in work not yet paid for (WIP and receivables)', -split.working_capital_cents],
    ['Less: held back by the agreement', -split.retained_cents],
    ['Less: paid to partners who left during the year', -split.departed_cents],
  ];
  return (
    <Card withBorder data-testid="profit-split">
      <Title order={4}>Last year&apos;s profit, and what the partners shared</Title>
      <Table>
        <Table.Tbody>
          {rows.map(([label, cents]) => (
            <Table.Tr key={label}>
              <Table.Td>
                <Glossed text={label} />
              </Table.Td>
              <Table.Td className="tst-num" ta="right">
                {formatMoneyWhole(cents)}
              </Table.Td>
            </Table.Tr>
          ))}
          <Table.Tr>
            <Table.Td fw={600}>
              <Glossed text="Shared among the equity partners" />
            </Table.Td>
            <Table.Td className="tst-num" ta="right" fw={600} data-testid="profit-shared">
              {formatMoneyWhole(split.shared_cents)}
            </Table.Td>
          </Table.Tr>
        </Table.Tbody>
      </Table>
      <Text size="xs" c="dimmed">
        Partners are paid from cash, so profit still in unpaid bills is shared when it is collected.
      </Text>
    </Card>
  );
}
