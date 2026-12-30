import { useUiStore } from '../../../../app/uiStore'
import { useCorridorForecastQuery, useTripPlanQuery } from '../../../../data/queries/tripQueries'

export function useTripMap() {
  const submittedTrip = useUiStore((state) => state.submittedTrip)
  const interval = useUiStore((state) => state.sampleIntervalMiles)
  const storedRouteName = useUiStore((state) => state.selectedRouteName)
  const selectedCheckpoint = useUiStore((state) => state.selectedCheckpoint)
  const forecastHour = useUiStore((state) => state.forecastHour)
  const selectRoute = useUiStore((state) => state.selectRoute)
  const selectCheckpoint = useUiStore((state) => state.selectCheckpoint)
  const planQuery = useTripPlanQuery(submittedTrip, interval)
  const corridorQuery = useCorridorForecastQuery(submittedTrip)
  const plan = planQuery.data

  const selectedRoute = plan?.routes.find((route) => route.name === selectedCheckpoint?.routeName)
  const checkpoint = selectedRoute?.checkpoints[selectedCheckpoint?.index ?? -1]

  return {
    submittedTrip,
    plan,
    corridor: corridorQuery.data,
    forecastHour,
    selectedRouteName: storedRouteName ?? plan?.recommendation.routeName ?? null,
    selectedCheckpoint,
    popup: selectedRoute && checkpoint ? { route: selectedRoute, checkpoint } : null,
    isLoadingPlan: planQuery.isFetching && !planQuery.isPlaceholderData,
    selectRoute,
    selectCheckpoint,
  }
}
