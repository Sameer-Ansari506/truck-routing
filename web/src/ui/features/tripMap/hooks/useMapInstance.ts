import { Map as MapLibreMap, NavigationControl, setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url'
import { type RefObject, useEffect, useState } from 'react'

import { addCheckpointLayers } from '../layers/checkpointLayers'
import { addCorridorLayers } from '../layers/corridorLayers'
import { BASEMAP_STYLE_URL, LAYER } from '../layers/mapIds'
import { addRouteLayers } from '../layers/routeLayers'

const CONTINENTAL_US_CENTER: [number, number] = [-97, 39]

// MapLibre builds its worker URL at runtime, which bundlers cannot follow, so point it at the emitted file.
setWorkerUrl(workerUrl)

/** Creates the map once and adds every trip source and layer, empty, on load. */
export function useMapInstance(containerRef: RefObject<HTMLDivElement | null>) {
  const [map, setMap] = useState<MapLibreMap | null>(null)

  useEffect(() => {
    const container = containerRef.current
    if (!container) return
    const instance = new MapLibreMap({
      container,
      style: BASEMAP_STYLE_URL,
      center: CONTINENTAL_US_CENTER,
      zoom: 3.4,
      attributionControl: { compact: true },
    })
    instance.addControl(new NavigationControl({ showCompass: false }), 'top-right')
    instance.on('load', () => {
      const firstLabelLayer = instance.getStyle().layers.find((layer) => layer.type === 'symbol')
      addCorridorLayers(instance, firstLabelLayer?.id)
      addRouteLayers(instance)
      addCheckpointLayers(instance)
      instance.moveLayer(LAYER.routeLabel)
      setMap(instance)
    })
    return () => {
      instance.remove()
    }
  }, [containerRef])

  return map
}
