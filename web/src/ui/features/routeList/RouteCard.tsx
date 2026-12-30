import { formatDateTime, formatDuration, formatMiles } from '../../../core/formatters'
import type { Recommendation, RouteOption } from '../../../data/models/trip'
import { Badge, RiskBadge } from '../../components/Badge'
import { Card } from '../../components/Card'
import { RiskBreakdown } from './RiskBreakdown'

interface RouteCardProps {
  route: RouteOption
  recommendation: Recommendation
  isSelected: boolean
  onSelect: () => void
}

export function RouteCard({ route, recommendation, isSelected, onSelect }: RouteCardProps) {
  return (
    <Card className={`transition-shadow ${isSelected ? 'ring-2 ring-accent' : 'hover:shadow-md'}`}>
      <button
        type="button"
        onClick={onSelect}
        aria-pressed={isSelected}
        className="w-full rounded-xl p-4 text-left focus-visible:outline-2 focus-visible:outline-accent"
      >
        <div className="flex items-center justify-between gap-2">
          <h3 className="text-base font-semibold">{route.name}</h3>
          {route.isRecommended && (
            <Badge tone={recommendation.isSafe ? 'accent' : 'warning'}>
              {recommendation.isSafe ? 'Recommended' : 'Least risky'}
            </Badge>
          )}
        </div>
        {route.isRecommended && <p className="mt-1 text-sm text-muted">{recommendation.reason}</p>}

        <dl className="mt-3 grid grid-cols-3 gap-2 text-sm">
          <div>
            <dt className="text-xs text-muted">Distance</dt>
            <dd className="font-semibold tabular-nums">{formatMiles(route.distanceMiles)}</dd>
          </div>
          <div>
            <dt className="text-xs text-muted">Travel time</dt>
            <dd className="font-semibold tabular-nums">
              {formatDuration(route.travelTimeSeconds)}
            </dd>
          </div>
          <div>
            <dt className="text-xs text-muted">Average risk</dt>
            <dd className="flex items-center gap-1 font-semibold tabular-nums">
              {route.averageRisk.toFixed(2)} <RiskBadge level={route.averageLevel} />
            </dd>
          </div>
          <div className="col-span-3">
            <dt className="text-xs text-muted">Arrival</dt>
            <dd className="font-semibold">{formatDateTime(route.arrivalTime)}</dd>
          </div>
        </dl>

        <div className="mt-3">
          <p className="mb-1 text-xs text-muted">Miles at each risk level</p>
          <RiskBreakdown milesByLevel={route.milesByLevel} totalMiles={route.distanceMiles} />
        </div>
      </button>
    </Card>
  )
}
