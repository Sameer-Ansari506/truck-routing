import type { RiskScore } from '../../data/models/corridor'
import type { RiskLevelKey } from '../../data/models/riskLevel'

export interface RiskStyle {
  key: RiskLevelKey
  label: string
  color: string
  textColor: string
}

export const RISK_STYLES: Record<RiskLevelKey, RiskStyle> = {
  low: { key: 'low', label: 'Low', color: '#2f9e44', textColor: '#ffffff' },
  moderate: { key: 'moderate', label: 'Moderate', color: '#f2c200', textColor: '#1f2937' },
  high: { key: 'high', label: 'High', color: '#f76707', textColor: '#ffffff' },
  severe: { key: 'severe', label: 'Severe', color: '#d6336c', textColor: '#ffffff' },
  noTravel: { key: 'noTravel', label: 'No Travel', color: '#5f3dc4', textColor: '#ffffff' },
}

export const RISK_STYLES_BY_SCORE: readonly RiskStyle[] = [
  RISK_STYLES.low,
  RISK_STYLES.moderate,
  RISK_STYLES.high,
  RISK_STYLES.severe,
  RISK_STYLES.noTravel,
]

export function riskStyleForScore(score: RiskScore): RiskStyle {
  return RISK_STYLES_BY_SCORE[score] ?? RISK_STYLES.low
}
