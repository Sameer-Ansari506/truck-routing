import type { GeoJSONSource, Map as MapLibreMap } from 'maplibre-gl'
import { LngLatBounds } from 'maplibre-gl'
import { useEffect, useRef } from 'react'

import type { SelectedCheckpoint } from '../../../../app/uiStore'
import type { CorridorForecast } from '../../../../data/models/corridor'
import type { TripPlan, TripRequest } from '../../../../data/models/trip'
import {
  checkpointsToGeoJson,
  highlightRouteCheckpoints,
  markSelectedCheckpoint,
} from '../layers/checkpointLayers'
import { corridorToGeoJson, showForecastHour } from '../layers/corridorLayers'
import { SOURCE } from '../layers/mapIds'
import { highlightRoute, routesToGeoJson } from '../layers/routeLayers'

interface TripLayerState {
  submittedTrip: TripRequest | null
  plan: TripPlan | undefined
  corridor: CorridorForecast | undefined
  forecastHour: number
  selectedRouteName: string | null
  selectedCheckpoint: SelectedCheckpoint | null
}

function geoJsonSource(map: MapLibreMap, id: string): GeoJSONSource | undefined {
  return map.getSource<GeoJSONSource>(id)
}

function fitToRoutes(map: MapLibreMap, plan: TripPlan): void {
  const bounds = new LngLatBounds()
  for (const route of plan.routes) {
    for (const coordinate of route.geometry) bounds.extend(coordinate)
  }
  if (bounds.isEmpty()) return
  const padding = map.getContainer().clientWidth < 640 ? 32 : 72
  map.fitBounds(bounds, { padding, duration: 800 })
}

/** Pushes trip data into the existing sources; never recreates the map or its layers. */
export function useTripLayers(map: MapLibreMap | null, state: TripLayerState): void {
  const { submittedTrip, plan, corridor, forecastHour, selectedRouteName, selectedCheckpoint } =
    state
  const fittedTrip = useRef<TripRequest | null>(null)

  useEffect(() => {
    if (!map) return
    const routes = plan?.routes ?? []
    void geoJsonSource(map, SOURCE.routes)?.setData(routesToGeoJson(routes))
    void geoJsonSource(map, SOURCE.checkpoints)?.setData(checkpointsToGeoJson(routes))
    if (plan && fittedTrip.current !== submittedTrip) {
      fittedTrip.current = submittedTrip
      fitToRoutes(map, plan)
    }
  }, [map, plan, submittedTrip])

  useEffect(() => {
    if (!map) return
    highlightRoute(map, selectedRouteName)
    highlightRouteCheckpoints(map, selectedRouteName)
  }, [map, selectedRouteName])

  useEffect(() => {
    if (map) markSelectedCheckpoint(map, selectedCheckpoint)
  }, [map, selectedCheckpoint])

  useEffect(() => {
    if (!map) return
    map.removeFeatureState({ source: SOURCE.corridor })
    void geoJsonSource(map, SOURCE.corridor)?.setData(corridorToGeoJson(corridor))
  }, [map, corridor])

  useEffect(() => {
    if (map && corridor) showForecastHour(map, corridor, forecastHour)
  }, [map, corridor, forecastHour])
}
