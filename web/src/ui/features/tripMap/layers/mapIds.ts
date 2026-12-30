export const BASEMAP_STYLE_URL = 'https://tiles.openfreemap.org/styles/positron'
export const LABEL_FONT = ['Noto Sans Bold']

export const SOURCE = {
  corridor: 'corridor',
  routes: 'routes',
  checkpoints: 'checkpoints',
} as const

export const LAYER = {
  corridorFill: 'corridor-fill',
  routeCasing: 'route-casing',
  routeLine: 'route-line',
  routeLabel: 'route-label',
  checkpointCircle: 'checkpoint-circle',
  checkpointSelected: 'checkpoint-selected',
} as const
