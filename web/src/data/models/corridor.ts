/** Risk level as a number: 0 = Low, 1 = Moderate, 2 = High, 3 = Severe, 4 = No Travel. */
export type RiskScore = 0 | 1 | 2 | 3 | 4

export interface CorridorCell {
  id: number
  bounds: [west: number, south: number, east: number, north: number]
  windMph: number[]
  rainInPerHr: number[]
  snowInPerHr: number[]
  levels: RiskScore[]
}

export interface CorridorForecast {
  hours: string[]
  cells: CorridorCell[]
}
