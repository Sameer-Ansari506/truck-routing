import {
  formatDateTime,
  formatMiles,
  formatPrecipitation,
  formatWind,
} from '../../../core/formatters'
import type { Checkpoint, RouteOption } from '../../../data/models/trip'
import { RiskBadge } from '../../components/Badge'

interface CheckpointPopupProps {
  route: RouteOption
  checkpoint: Checkpoint
}

export function CheckpointPopup({ route, checkpoint }: CheckpointPopupProps) {
  const rows: [string, string][] = [
    ['ETA', formatDateTime(checkpoint.eta)],
    ['Wind', formatWind(checkpoint.windMph)],
    ['Gusts', formatWind(checkpoint.gustMph)],
    ['Rain', formatPrecipitation(checkpoint.rainInPerHr)],
    ['Snow', formatPrecipitation(checkpoint.snowInPerHr)],
  ]
  return (
    <div className="font-sans text-ink">
      <div className="flex items-center justify-between gap-3 pr-4">
        <p className="text-sm font-semibold">{route.name}</p>
        <RiskBadge level={checkpoint.level} />
      </div>
      <p className="text-xs text-muted">
        {formatMiles(checkpoint.milesFromOrigin)} of {formatMiles(route.distanceMiles)} from origin
      </p>
      <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
        {rows.map(([label, value]) => (
          <div key={label} className="contents">
            <dt className="text-muted">{label}</dt>
            <dd className="font-medium tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
    </div>
  )
}
