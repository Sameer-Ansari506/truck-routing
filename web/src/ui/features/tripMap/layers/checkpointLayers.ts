import type { ExpressionSpecification } from '@maplibre/maplibre-gl-style-spec'
import type { FeatureCollection, Point } from 'geojson'
import type { Map as MapLibreMap } from 'maplibre-gl'

import type { RouteOption } from '../../../../data/models/trip'
import type { SelectedCheckpoint } from '../../../../app/uiStore'
import { RISK_STYLES } from '../../../theme/risk'
import { ROUTE_COLORS } from '../../../theme/tokens'
import { LAYER, SOURCE } from './mapIds'

const LEVEL_COLOR: ExpressionSpecification = [
  'match',
  ['get', 'level'],
  'low',
  RISK_STYLES.low.color,
  'moderate',
  RISK_STYLES.moderate.color,
  'high',
  RISK_STYLES.high.color,
  'severe',
  RISK_STYLES.severe.color,
  'noTravel',
  RISK_STYLES.noTravel.color,
  '#999999',
]

export function addCheckpointLayers(map: MapLibreMap): void {
  map.addSource(SOURCE.checkpoints, { type: 'geojson', data: checkpointsToGeoJson([]) })
  map.addLayer({
    id: LAYER.checkpointCircle,
    type: 'circle',
    source: SOURCE.checkpoints,
    paint: {
      'circle-color': LEVEL_COLOR,
      'circle-radius': 5,
      'circle-stroke-color': '#ffffff',
      'circle-stroke-width': 1.5,
    },
  })
  map.addLayer({
    id: LAYER.checkpointSelected,
    type: 'circle',
    source: SOURCE.checkpoints,
    filter: ['==', ['get', 'index'], -1],
    paint: {
      'circle-radius': 10,
      'circle-color': 'rgba(0, 0, 0, 0)',
      'circle-stroke-color': ROUTE_COLORS.selected,
      'circle-stroke-width': 3,
    },
  })
}

export function checkpointsToGeoJson(routes: RouteOption[]): FeatureCollection<Point> {
  return {
    type: 'FeatureCollection',
    features: routes.flatMap((route) =>
      route.checkpoints.map((checkpoint) => ({
        type: 'Feature' as const,
        properties: { routeName: route.name, index: checkpoint.index, level: checkpoint.level },
        geometry: {
          type: 'Point' as const,
          coordinates: [checkpoint.longitude, checkpoint.latitude],
        },
      })),
    ),
  }
}

export function highlightRouteCheckpoints(map: MapLibreMap, selectedName: string | null): void {
  const isSelected: ExpressionSpecification = ['==', ['get', 'routeName'], selectedName ?? '']
  map.setLayoutProperty(LAYER.checkpointCircle, 'circle-sort-key', ['case', isSelected, 1, 0])
  map.setPaintProperty(LAYER.checkpointCircle, 'circle-radius', ['case', isSelected, 6, 3.5])
  map.setPaintProperty(LAYER.checkpointCircle, 'circle-opacity', ['case', isSelected, 1, 0.45])
  map.setPaintProperty(LAYER.checkpointCircle, 'circle-stroke-opacity', [
    'case',
    isSelected,
    1,
    0.45,
  ])
}

export function markSelectedCheckpoint(
  map: MapLibreMap,
  selected: SelectedCheckpoint | null,
): void {
  map.setFilter(
    LAYER.checkpointSelected,
    selected
      ? [
          'all',
          ['==', ['get', 'routeName'], selected.routeName],
          ['==', ['get', 'index'], selected.index],
        ]
      : ['==', ['get', 'index'], -1],
  )
}
