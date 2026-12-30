import 'maplibre-gl/dist/maplibre-gl.css'

import { useCallback, useRef } from 'react'
import { createPortal } from 'react-dom'

import { Spinner } from '../../components/Spinner'
import { CheckpointPopup } from './CheckpointPopup'
import { useCheckpointPopup } from './hooks/useCheckpointPopup'
import { useMapInstance } from './hooks/useMapInstance'
import { useMapInteractions } from './hooks/useMapInteractions'
import { useTripLayers } from './hooks/useTripLayers'
import { useTripMap } from './hooks/useTripMap'
import { MapLegend } from './MapLegend'

export default function TripMap() {
  const containerRef = useRef<HTMLDivElement>(null)
  const map = useMapInstance(containerRef)
  const tripMap = useTripMap()
  const { selectCheckpoint, selectRoute, popup } = tripMap

  useTripLayers(map, tripMap)
  useMapInteractions(map, { selectRoute, selectCheckpoint })
  const closePopup = useCallback(() => {
    selectCheckpoint(null)
  }, [selectCheckpoint])
  const popupContainer = useCheckpointPopup(map, popup?.checkpoint ?? null, closePopup)

  return (
    <div className="relative h-full w-full">
      <div ref={containerRef} className="h-full w-full" aria-label="Map of route options" />
      <div className="pointer-events-none absolute top-3 left-3">
        <MapLegend />
      </div>
      {tripMap.isLoadingPlan && (
        <div className="absolute top-3 left-1/2 -translate-x-1/2 rounded-full bg-white px-3 py-1.5 shadow">
          <Spinner label="Finding routes…" />
        </div>
      )}
      {popup &&
        createPortal(
          <CheckpointPopup route={popup.route} checkpoint={popup.checkpoint} />,
          popupContainer,
        )}
    </div>
  )
}
