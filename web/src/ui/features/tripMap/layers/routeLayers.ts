import type { ExpressionSpecification } from '@maplibre/maplibre-gl-style-spec'
import type { FeatureCollection, LineString } from 'geojson'
import type { Map as MapLibreMap } from 'maplibre-gl'

import { formatDuration, formatMiles } from '../../../../core/formatters'
import type { RouteOption } from '../../../../data/models/trip'
import { ROUTE_COLORS } from '../../../theme/tokens'
import { LABEL_FONT, LAYER, SOURCE } from './mapIds'

export function addRouteLayers(map: MapLibreMap): void {
  map.addSource(SOURCE.routes, {
    type: 'geojson',
    data: routesToGeoJson([]),
  })
  map.addLayer({
    id: LAYER.routeCasing,
    type: 'line',
    source: SOURCE.routes,
    layout: { 'line-join': 'round', 'line-cap': 'round' },
    paint: { 'line-color': ROUTE_COLORS.casing, 'line-width': 8 },
  })
  map.addLayer({
    id: LAYER.routeLine,
    type: 'line',
    source: SOURCE.routes,
    layout: { 'line-join': 'round', 'line-cap': 'round' },
    paint: { 'line-color': ROUTE_COLORS.other, 'line-width': 4 },
  })
  map.addLayer({
    id: LAYER.routeLabel,
    type: 'symbol',
    source: SOURCE.routes,
    layout: {
      'symbol-placement': 'line-center',
      'text-field': ['get', 'label'],
      'text-font': LABEL_FONT,
      'text-size': 12,
      'text-allow-overlap': false,
    },
    paint: {
      'text-color': ROUTE_COLORS.selected,
      'text-halo-color': '#ffffff',
      'text-halo-width': 2,
    },
  })
}

export function routesToGeoJson(routes: RouteOption[]): FeatureCollection<LineString> {
  return {
    type: 'FeatureCollection',
    features: routes.map((route) => ({
      type: 'Feature',
      properties: {
        name: route.name,
        label: `${route.name} · ${formatMiles(route.distanceMiles)} · ${formatDuration(route.travelTimeSeconds)}`,
      },
      geometry: { type: 'LineString', coordinates: route.geometry },
    })),
  }
}

export function highlightRoute(map: MapLibreMap, selectedName: string | null): void {
  const isSelected: ExpressionSpecification = ['==', ['get', 'name'], selectedName ?? '']
  const sortKey: ExpressionSpecification = ['case', isSelected, 1, 0]
  map.setLayoutProperty(LAYER.routeCasing, 'line-sort-key', sortKey)
  map.setLayoutProperty(LAYER.routeLine, 'line-sort-key', sortKey)
  map.setPaintProperty(LAYER.routeLine, 'line-color', [
    'case',
    isSelected,
    ROUTE_COLORS.selected,
    ROUTE_COLORS.other,
  ])
  map.setPaintProperty(LAYER.routeLine, 'line-width', ['case', isSelected, 6, 3.5])
  map.setPaintProperty(LAYER.routeLine, 'line-opacity', ['case', isSelected, 1, 0.55])
  map.setPaintProperty(LAYER.routeCasing, 'line-opacity', ['case', isSelected, 1, 0.5])
  map.setPaintProperty(LAYER.routeLabel, 'text-opacity', ['case', isSelected, 1, 0.6])
}
