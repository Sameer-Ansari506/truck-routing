import type { ExpressionSpecification } from '@maplibre/maplibre-gl-style-spec'
import type { Feature, FeatureCollection, LineString, Point, Position } from 'geojson'
import type { Map as MapLibreMap } from 'maplibre-gl'

import { formatDuration, formatMiles } from '../../../../core/formatters'
import type { RouteOption } from '../../../../data/models/trip'
import { ROUTE_COLORS } from '../../../theme/tokens'
import { LABEL_FONT, LAYER, SOURCE } from './mapIds'

const IS_LINE: ExpressionSpecification = ['==', ['geometry-type'], 'LineString']
const IS_POINT: ExpressionSpecification = ['==', ['geometry-type'], 'Point']

export function addRouteLayers(map: MapLibreMap): void {
  map.addSource(SOURCE.routes, {
    type: 'geojson',
    data: routesToGeoJson([]),
  })
  map.addLayer({
    id: LAYER.routeCasing,
    type: 'line',
    source: SOURCE.routes,
    filter: IS_LINE,
    layout: { 'line-join': 'round', 'line-cap': 'round' },
    paint: { 'line-color': ROUTE_COLORS.casing, 'line-width': 8 },
  })
  map.addLayer({
    id: LAYER.routeLine,
    type: 'line',
    source: SOURCE.routes,
    filter: IS_LINE,
    layout: { 'line-join': 'round', 'line-cap': 'round' },
    paint: { 'line-color': ROUTE_COLORS.other, 'line-width': 4 },
  })
  map.addLayer({
    id: LAYER.routeLabel,
    type: 'symbol',
    source: SOURCE.routes,
    filter: IS_POINT,
    layout: {
      'text-field': ['get', 'label'],
      'text-font': LABEL_FONT,
      'text-size': 12,
      'text-variable-anchor': ['bottom', 'top', 'left', 'right'],
      'text-radial-offset': 0.8,
      'text-justify': 'auto',
    },
    paint: {
      'text-color': ROUTE_COLORS.selected,
      'text-halo-color': '#ffffff',
      'text-halo-width': 2,
    },
  })
}

type RouteFeature = Feature<LineString | Point, { name: string; label: string }>

export function routesToGeoJson(routes: RouteOption[]): FeatureCollection<LineString | Point> {
  const features: RouteFeature[] = routes.flatMap((route) => {
    const properties = {
      name: route.name,
      label: `${route.name}\n${formatMiles(route.distanceMiles)} · ${formatDuration(route.travelTimeSeconds)}`,
    }
    const line: RouteFeature = {
      type: 'Feature',
      properties,
      geometry: { type: 'LineString', coordinates: route.geometry },
    }
    const middle = halfwayAlong(route.geometry)
    if (!middle) return [line]
    const label: RouteFeature = {
      type: 'Feature',
      properties,
      geometry: { type: 'Point', coordinates: middle },
    }
    return [line, label]
  })
  return { type: 'FeatureCollection', features }
}

function halfwayAlong(coordinates: Position[]): Position | undefined {
  const lengths = coordinates.slice(1).map((point, index) => {
    const previous = coordinates[index] ?? point
    return Math.hypot((point[0] ?? 0) - (previous[0] ?? 0), (point[1] ?? 0) - (previous[1] ?? 0))
  })
  let remaining = lengths.reduce((total, length) => total + length, 0) / 2
  for (const [index, length] of lengths.entries()) {
    if (remaining <= length) return coordinates[index + 1]
    remaining -= length
  }
  return coordinates[0]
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
  map.setLayoutProperty(LAYER.routeLabel, 'symbol-sort-key', ['case', isSelected, 0, 1])
  map.setPaintProperty(LAYER.routeLabel, 'text-opacity', ['case', isSelected, 1, 0.6])
}
