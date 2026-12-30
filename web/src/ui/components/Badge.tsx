import type { ReactNode } from 'react'

import type { RiskLevelKey } from '../../data/models/riskLevel'
import { RISK_STYLES } from '../theme/risk'

interface BadgeProps {
  children: ReactNode
  tone?: 'accent' | 'warning' | 'neutral'
}

const TONE_CLASSES = {
  accent: 'bg-accent text-white',
  warning: 'bg-red-700 text-white',
  neutral: 'bg-surface text-ink border border-line',
} as const

export function Badge({ children, tone = 'neutral' }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold whitespace-nowrap ${TONE_CLASSES[tone]}`}
    >
      {children}
    </span>
  )
}

export function RiskBadge({ level }: { level: RiskLevelKey }) {
  const style = RISK_STYLES[level]
  return (
    <span
      className="inline-flex items-center rounded-full px-2 py-0.5 text-xs font-semibold whitespace-nowrap"
      style={{ backgroundColor: style.color, color: style.textColor }}
    >
      {style.label}
    </span>
  )
}
