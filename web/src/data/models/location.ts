export interface LocationOption {
  label: string
  latitude: number
  longitude: number
}

export interface LocationSearchResponse {
  results: LocationOption[]
}
