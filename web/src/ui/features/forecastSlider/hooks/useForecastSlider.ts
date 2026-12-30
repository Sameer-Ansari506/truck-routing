import { useUiStore } from '../../../../app/uiStore'
import { FORECAST_HOURS } from '../../../../core/constants'
import { useCorridorForecastQuery } from '../../../../data/queries/tripQueries'

export function useForecastSlider() {
  const submittedTrip = useUiStore((state) => state.submittedTrip)
  const forecastHour = useUiStore((state) => state.forecastHour)
  const setForecastHour = useUiStore((state) => state.setForecastHour)
  const query = useCorridorForecastQuery(submittedTrip)

  return {
    hasTrip: submittedTrip !== null,
    hour: forecastHour,
    maxHour: FORECAST_HOURS,
    hourTime: query.data?.hours[forecastHour] ?? null,
    isLoading: query.isFetching,
    error: query.error,
    retry: () => void query.refetch(),
    setHour: setForecastHour,
  }
}
