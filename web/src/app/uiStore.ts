import { create } from 'zustand'

import { DEFAULT_SAMPLE_INTERVAL_MILES, type SampleIntervalMiles } from '../core/constants'
import type { TripRequest } from '../data/models/trip'

export interface SelectedCheckpoint {
  routeName: string
  index: number
}

interface UiState {
  submittedTrip: TripRequest | null
  sampleIntervalMiles: SampleIntervalMiles
  selectedRouteName: string | null
  selectedCheckpoint: SelectedCheckpoint | null
  forecastHour: number
  submitTrip: (trip: TripRequest) => void
  setSampleInterval: (miles: SampleIntervalMiles) => void
  selectRoute: (routeName: string) => void
  selectCheckpoint: (checkpoint: SelectedCheckpoint | null) => void
  setForecastHour: (hour: number) => void
}

export const useUiStore = create<UiState>()((set) => ({
  submittedTrip: null,
  sampleIntervalMiles: DEFAULT_SAMPLE_INTERVAL_MILES,
  selectedRouteName: null,
  selectedCheckpoint: null,
  forecastHour: 0,
  submitTrip: (trip) => {
    set({
      submittedTrip: trip,
      selectedRouteName: null,
      selectedCheckpoint: null,
      forecastHour: 0,
    })
  },
  setSampleInterval: (miles) => {
    set({ sampleIntervalMiles: miles, selectedCheckpoint: null })
  },
  selectRoute: (routeName) => {
    set({ selectedRouteName: routeName })
  },
  selectCheckpoint: (checkpoint) => {
    set(
      checkpoint
        ? { selectedCheckpoint: checkpoint, selectedRouteName: checkpoint.routeName }
        : { selectedCheckpoint: null },
    )
  },
  setForecastHour: (hour) => {
    set({ forecastHour: hour })
  },
}))
