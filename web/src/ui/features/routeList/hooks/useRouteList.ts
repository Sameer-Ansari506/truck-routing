import { useUiStore } from '../../../../app/uiStore'
import { useTripPlanQuery } from '../../../../data/queries/tripQueries'

export function useRouteList() {
  const submittedTrip = useUiStore((state) => state.submittedTrip)
  const interval = useUiStore((state) => state.sampleIntervalMiles)
  const selectedRouteName = useUiStore((state) => state.selectedRouteName)
  const selectRoute = useUiStore((state) => state.selectRoute)
  const setSampleInterval = useUiStore((state) => state.setSampleInterval)
  const query = useTripPlanQuery(submittedTrip, interval)
  const plan = query.data

  return {
    hasTrip: submittedTrip !== null,
    plan,
    isLoading: query.isPending && submittedTrip !== null,
    isRefreshing: query.isFetching && query.isPlaceholderData,
    error: query.error,
    retry: () => void query.refetch(),
    selectedRouteName: selectedRouteName ?? plan?.recommendation.routeName ?? null,
    selectRoute,
    interval,
    setSampleInterval,
  }
}
