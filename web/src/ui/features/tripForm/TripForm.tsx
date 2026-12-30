import { MAX_LOAD_LB, MIN_LOAD_LB } from '../../../core/constants'
import { Button } from '../../components/Button'
import { Spinner } from '../../components/Spinner'
import { TextField } from '../../components/TextField'
import { useTripForm } from './hooks/useTripForm'
import { LocationSearch } from './LocationSearch'

export function TripForm() {
  const { values, errors, setField, submit, minDeparture, isPlanning } = useTripForm()

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-1">
      <LocationSearch
        id="origin"
        label="Origin"
        value={values.origin}
        error={errors.origin}
        onChange={(location) => {
          setField('origin', location)
        }}
      />
      <LocationSearch
        id="destination"
        label="Destination"
        value={values.destination}
        error={errors.destination}
        onChange={(location) => {
          setField('destination', location)
        }}
      />
      <div className="grid grid-cols-[1.5fr_1fr] gap-3">
        <TextField
          id="departure"
          label="Departure"
          type="datetime-local"
          min={minDeparture}
          value={values.departureLocal}
          error={errors.departureLocal}
          onChange={(event) => {
            setField('departureLocal', event.target.value)
          }}
        />
        <TextField
          id="load-weight"
          label="Load weight (lb)"
          type="number"
          inputMode="numeric"
          min={MIN_LOAD_LB}
          max={MAX_LOAD_LB}
          step={1000}
          value={values.loadWeightLb}
          error={errors.loadWeightLb}
          onChange={(event) => {
            setField('loadWeightLb', event.target.value)
          }}
        />
      </div>
      <Button type="submit" disabled={isPlanning} className="mt-1 w-full">
        {isPlanning ? <Spinner label="Planning routes…" tone="inverse" /> : 'Plan routes'}
      </Button>
    </form>
  )
}
