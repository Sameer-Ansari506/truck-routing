export const SAMPLE_INTERVALS_MILES = [10, 25, 50] as const
export type SampleIntervalMiles = (typeof SAMPLE_INTERVALS_MILES)[number]
export const DEFAULT_SAMPLE_INTERVAL_MILES: SampleIntervalMiles = 25

export const FORECAST_HOURS = 48
export const MIN_LOAD_LB = 1
export const MAX_LOAD_LB = 80_000
export const DEFAULT_LOAD_LB = 42_000
export const MIN_LOCATION_QUERY_LENGTH = 3
export const LOCATION_SEARCH_DEBOUNCE_MS = 300
