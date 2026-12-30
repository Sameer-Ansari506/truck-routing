import type { SampleIntervalMiles } from '../../core/constants'
import type { CorridorForecast } from '../models/corridor'
import type { TripPlan, TripRequest } from '../models/trip'
import { apiClient } from '../network/apiClient'

export const tripRepository = {
  planTrip(
    trip: TripRequest,
    sampleIntervalMiles: SampleIntervalMiles,
    signal?: AbortSignal,
  ): Promise<TripPlan> {
    return apiClient.post<TripPlan>('/trip-plans', { ...trip, sampleIntervalMiles }, signal)
  },
  getCorridorForecast(trip: TripRequest, signal?: AbortSignal): Promise<CorridorForecast> {
    return apiClient.post<CorridorForecast>('/corridor-forecast', trip, signal)
  },
}
