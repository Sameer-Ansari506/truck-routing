import { useUiStore } from '../../../../app/uiStore'
import { useIsSlow } from '../../../../core/useIsSlow'
import { useTripPlanQuery } from '../../../../data/queries/tripQueries'

const SLOW_REQUEST_MS = 8000

export function useRouteList() {
  const submittedTrip = useUiStore((state) => state.submittedTrip)
  const interval = useUiStore((state) => state.sampleIntervalMiles)
  const selectedRouteName = useUiStore((state) => state.selectedRouteName)
  const selectRoute = useUiStore((state) => state.selectRoute)
  const setSampleInterval = useUiStore((state) => state.setSampleInterval)
  const query = useTripPlanQuery(submittedTrip, interval)
  const plan = query.data
  const isLoading = query.isPending && submittedTrip !== null
  const isSlow = useIsSlow(isLoading, SLOW_REQUEST_MS)

  return {
    hasTrip: submittedTrip !== null,
    plan,
    isLoading,
    isSlow,
    isRefreshing: query.isFetching && query.isPlaceholderData,
    error: query.error,
    retry: () => void query.refetch(),
    selectedRouteName: selectedRouteName ?? plan?.recommendation.routeName ?? null,
    selectRoute,
    interval,
    setSampleInterval,
  }
}
