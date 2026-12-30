import type { ExpressionSpecification } from '@maplibre/maplibre-gl-style-spec'
import type { FeatureCollection, Polygon } from 'geojson'
import type { Map as MapLibreMap } from 'maplibre-gl'

import type { CorridorForecast } from '../../../../data/models/corridor'
import { RISK_STYLES } from '../../../theme/risk'
import { LAYER, SOURCE } from './mapIds'

const CELL_LEVEL: ExpressionSpecification = ['coalesce', ['feature-state', 'level'], -1]

// Colour comes from feature state so the slider never rebuilds the source.
const CELL_COLOR: ExpressionSpecification = [
  'match',
  CELL_LEVEL,
  0,
  RISK_STYLES.low.color,
  1,
  RISK_STYLES.moderate.color,
  2,
  RISK_STYLES.high.color,
  3,
  RISK_STYLES.severe.color,
  4,
  RISK_STYLES.noTravel.color,
  'rgba(0, 0, 0, 0)',
]

export function addCorridorLayers(map: MapLibreMap, beforeLayerId: string | undefined): void {
  map.addSource(SOURCE.corridor, { type: 'geojson', data: emptyCollection() })
  map.addLayer(
    {
      id: LAYER.corridorFill,
      type: 'fill',
      source: SOURCE.corridor,
      paint: {
        'fill-color': CELL_COLOR,
        'fill-opacity': ['match', CELL_LEVEL, 0, 0.14, 0.42],
        'fill-outline-color': 'rgba(255, 255, 255, 0.35)',
      },
    },
    beforeLayerId,
  )
}

function emptyCollection(): FeatureCollection<Polygon> {
  return { type: 'FeatureCollection', features: [] }
}

export function corridorToGeoJson(
  corridor: CorridorForecast | undefined,
): FeatureCollection<Polygon> {
  if (!corridor) return emptyCollection()
  return {
    type: 'FeatureCollection',
    features: corridor.cells.map(({ id, bounds: [west, south, east, north] }) => ({
      type: 'Feature',
      id,
      properties: {},
      geometry: {
        type: 'Polygon',
        coordinates: [
          [
            [west, south],
            [east, south],
            [east, north],
            [west, north],
            [west, south],
          ],
        ],
      },
    })),
  }
}

export function showForecastHour(map: MapLibreMap, corridor: CorridorForecast, hour: number): void {
  for (const cell of corridor.cells) {
    map.setFeatureState({ source: SOURCE.corridor, id: cell.id }, { level: cell.levels[hour] })
  }
}
