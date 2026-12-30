import { type Map as MapLibreMap, Popup } from 'maplibre-gl'
import { useEffect, useState } from 'react'

interface PopupTarget {
  longitude: number
  latitude: number
}

/** A MapLibre popup whose content React renders through a portal. */
export function useCheckpointPopup(
  map: MapLibreMap | null,
  target: PopupTarget | null,
  onClose: () => void,
): HTMLDivElement {
  const [container] = useState(() => document.createElement('div'))
  const [popup] = useState(() => new Popup({ closeOnClick: false, maxWidth: '280px', offset: 12 }))

  useEffect(() => {
    popup.setDOMContent(container)
    popup.on('close', onClose)
    return () => {
      popup.off('close', onClose)
    }
  }, [popup, container, onClose])

  const longitude = target?.longitude
  const latitude = target?.latitude
  useEffect(() => {
    if (!map) return
    if (longitude !== undefined && latitude !== undefined) {
      popup.setLngLat([longitude, latitude])
      if (!popup.isOpen()) popup.addTo(map)
    } else if (popup.isOpen()) {
      popup.remove()
    }
  }, [map, popup, longitude, latitude])

  useEffect(
    () => () => {
      popup.remove()
    },
    [popup],
  )

  return container
}
