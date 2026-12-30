import { keepPreviousData, useQuery } from '@tanstack/react-query'

import type { SampleIntervalMiles } from '../../core/constants'
import type { TripRequest } from '../models/trip'
import { tripRepository } from '../repositories/tripRepository'

export function useTripPlanQuery(trip: TripRequest | null, interval: SampleIntervalMiles) {
  return useQuery({
    queryKey: ['tripPlan', trip, interval],
    queryFn: ({ signal }) => {
      if (!trip) throw new Error('No trip submitted')
      return tripRepository.planTrip(trip, interval, signal)
    },
    enabled: trip !== null,
    // Keep the previous plan on screen while a new spacing loads, so nothing jumps.
    placeholderData: keepPreviousData,
  })
}

export function useCorridorForecastQuery(trip: TripRequest | null) {
  return useQuery({
    queryKey: ['corridorForecast', trip],
    queryFn: ({ signal }) => {
      if (!trip) throw new Error('No trip submitted')
      return tripRepository.getCorridorForecast(trip, signal)
    },
    enabled: trip !== null,
  })
}
