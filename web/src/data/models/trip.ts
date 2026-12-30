import type { LocationOption } from './location'
import type { RiskLevelKey } from './riskLevel'

export interface TripRequest {
  origin: LocationOption
  destination: LocationOption
  departureTime: string
  loadWeightLb: number
}

export interface Checkpoint {
  index: number
  latitude: number
  longitude: number
  milesFromOrigin: number
  eta: string
  windMph: number
  gustMph: number
  rainInPerHr: number
  snowInPerHr: number
  level: RiskLevelKey
}

export interface RouteOption {
  name: string
  isRecommended: boolean
  distanceMiles: number
  travelTimeSeconds: number
  departureTime: string
  arrivalTime: string
  averageRisk: number
  averageLevel: RiskLevelKey
  milesByLevel: Record<RiskLevelKey, number>
  geometry: [number, number][]
  checkpoints: Checkpoint[]
}

export interface Recommendation {
  routeName: string
  reason: string
  decidingFactor: string
  isSafe: boolean
}

export interface TripPlan {
  routes: RouteOption[]
  recommendation: Recommendation
  notice: string | null
}
