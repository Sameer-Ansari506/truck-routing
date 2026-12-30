import type { Map as MapLibreMap, MapLayerMouseEvent, MapMouseEvent } from 'maplibre-gl'
import { useEffect } from 'react'

import type { SelectedCheckpoint } from '../../../../app/uiStore'
import { LAYER } from '../layers/mapIds'

interface Handlers {
  selectRoute: (routeName: string) => void
  selectCheckpoint: (checkpoint: SelectedCheckpoint | null) => void
}

const CLICKABLE_LAYERS = [LAYER.checkpointCircle, LAYER.routeLabel, LAYER.routeLine]
const ROUTE_LAYERS: string[] = [LAYER.routeLabel, LAYER.routeLine]

export function useMapInteractions(map: MapLibreMap | null, handlers: Handlers): void {
  const { selectRoute, selectCheckpoint } = handlers

  useEffect(() => {
    if (!map) return

    function handleClick(event: MapMouseEvent) {
      if (!map) return
      const [feature] = map.queryRenderedFeatures(event.point, { layers: CLICKABLE_LAYERS })
      const properties = feature?.properties
      if (feature?.layer.id === LAYER.checkpointCircle && properties) {
        selectCheckpoint({
          routeName: String(properties.routeName),
          index: Number(properties.index),
        })
      } else if (feature && ROUTE_LAYERS.includes(feature.layer.id) && properties) {
        selectRoute(String(properties.name))
        selectCheckpoint(null)
      } else {
        selectCheckpoint(null)
      }
    }

    function showPointer(event: MapLayerMouseEvent) {
      event.target.getCanvas().style.cursor = 'pointer'
    }

    function hidePointer(event: MapLayerMouseEvent) {
      event.target.getCanvas().style.cursor = ''
    }

    map.on('click', handleClick)
    for (const layer of CLICKABLE_LAYERS) {
      map.on('mouseenter', layer, showPointer)
      map.on('mouseleave', layer, hidePointer)
    }
    return () => {
      map.off('click', handleClick)
      for (const layer of CLICKABLE_LAYERS) {
        map.off('mouseenter', layer, showPointer)
        map.off('mouseleave', layer, hidePointer)
      }
    }
  }, [map, selectRoute, selectCheckpoint])
}
