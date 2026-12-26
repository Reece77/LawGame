import { useParams } from 'react-router';
import { energyNote, useEnergy } from '../lib/previewsApi';

// PT-M30f (issue 70, A-5): what a button spends, in its own label: "Pitch (15 energy)". The
// cost is the API's; a free action shows nothing. In a table's rows, say it once above.
export function EnergyCost({ action }: { action: string }) {
  const { slug = '' } = useParams();
  return <>{energyNote(useEnergy(slug).data, action)}</>;
}
