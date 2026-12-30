import { type SyntheticEvent, useState } from 'react'

import { useUiStore } from '../../../../app/uiStore'
import { DEFAULT_LOAD_LB, MAX_LOAD_LB, MIN_LOAD_LB } from '../../../../core/constants'
import { toIsoWithOffset, toLocalInputValue } from '../../../../core/formatters'
import type { LocationOption } from '../../../../data/models/location'
import { useTripPlanQuery } from '../../../../data/queries/tripQueries'

export interface TripFormValues {
  origin: LocationOption | null
  destination: LocationOption | null
  departureLocal: string
  loadWeightLb: string
}

export type TripFormErrors = Partial<Record<keyof TripFormValues, string>>

const DEFAULT_ORIGIN: LocationOption = {
  label: 'Kansas City, MO',
  latitude: 39.0997,
  longitude: -94.5786,
}
const DEFAULT_DESTINATION: LocationOption = {
  label: 'Denver, CO',
  latitude: 39.7392,
  longitude: -104.9903,
}

function nextFullHour(): Date {
  const date = new Date()
  date.setHours(date.getHours() + 1, 0, 0, 0)
  return date
}

function initialValues(): TripFormValues {
  return {
    origin: DEFAULT_ORIGIN,
    destination: DEFAULT_DESTINATION,
    departureLocal: toLocalInputValue(nextFullHour()),
    loadWeightLb: String(DEFAULT_LOAD_LB),
  }
}

function validate(values: TripFormValues): TripFormErrors {
  const errors: TripFormErrors = {}
  if (!values.origin) errors.origin = 'Choose a starting point from the list.'
  if (!values.destination) errors.destination = 'Choose a destination from the list.'
  if (
    values.origin &&
    values.destination &&
    values.origin.latitude === values.destination.latitude &&
    values.origin.longitude === values.destination.longitude
  ) {
    errors.destination = 'Origin and destination must be different places.'
  }
  const departure = new Date(values.departureLocal)
  if (Number.isNaN(departure.getTime())) {
    errors.departureLocal = 'Enter a departure date and time.'
  } else if (departure.getTime() < Date.now() - 5 * 60 * 1000) {
    errors.departureLocal = 'The departure time is in the past.'
  }
  const load = Number(values.loadWeightLb)
  if (!Number.isInteger(load) || load < MIN_LOAD_LB || load > MAX_LOAD_LB) {
    errors.loadWeightLb = 'Load weight must be between 1 and 80,000 lb.'
  }
  return errors
}

export function useTripForm() {
  const [values, setValues] = useState<TripFormValues>(initialValues)
  const [errors, setErrors] = useState<TripFormErrors>({})
  const submittedTrip = useUiStore((state) => state.submittedTrip)
  const interval = useUiStore((state) => state.sampleIntervalMiles)
  const submitTrip = useUiStore((state) => state.submitTrip)
  const plan = useTripPlanQuery(submittedTrip, interval)

  function setField<K extends keyof TripFormValues>(field: K, value: TripFormValues[K]) {
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
  }

  function submit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault()
    const found = validate(values)
    setErrors(found)
    if (Object.keys(found).length > 0 || !values.origin || !values.destination) return
    submitTrip({
      origin: values.origin,
      destination: values.destination,
      departureTime: toIsoWithOffset(new Date(values.departureLocal)),
      loadWeightLb: Number(values.loadWeightLb),
    })
  }

  return {
    values,
    errors,
    setField,
    submit,
    minDeparture: toLocalInputValue(new Date()),
    isPlanning: plan.isFetching && !plan.isPlaceholderData,
  }
}
