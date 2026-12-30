import { RISK_LEVEL_KEYS, type RiskLevelKey } from '../../../data/models/riskLevel'
import { formatMiles } from '../../../core/formatters'
import { RISK_STYLES } from '../../theme/risk'

interface RiskBreakdownProps {
  milesByLevel: Record<RiskLevelKey, number>
  totalMiles: number
}

export function RiskBreakdown({ milesByLevel, totalMiles }: RiskBreakdownProps) {
  return (
    <div>
      <div className="flex h-2 overflow-hidden rounded-full bg-surface" aria-hidden="true">
        {RISK_LEVEL_KEYS.map((level) => (
          <div
            key={level}
            style={{
              width: `${(milesByLevel[level] / totalMiles) * 100}%`,
              backgroundColor: RISK_STYLES[level].color,
            }}
          />
        ))}
      </div>
      <dl className="mt-2 grid grid-cols-5 gap-1 text-center">
        {RISK_LEVEL_KEYS.map((level) => (
          <div key={level}>
            <dt className="text-[11px] leading-tight text-muted">{RISK_STYLES[level].label}</dt>
            <dd className="text-xs font-semibold tabular-nums">
              {formatMiles(milesByLevel[level])}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  )
}
