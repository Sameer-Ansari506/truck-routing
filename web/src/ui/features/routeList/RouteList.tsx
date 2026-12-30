import { SAMPLE_INTERVALS_MILES, type SampleIntervalMiles } from '../../../core/constants'
import { Card } from '../../components/Card'
import { EmptyState } from '../../components/EmptyState'
import { ErrorMessage } from '../../components/ErrorMessage'
import { SelectField } from '../../components/SelectField'
import { Spinner } from '../../components/Spinner'
import { useRouteList } from './hooks/useRouteList'
import { RouteCard } from './RouteCard'

const INTERVAL_OPTIONS = SAMPLE_INTERVALS_MILES.map((miles) => ({
  value: String(miles),
  label: `Every ${miles} miles`,
}))

function RouteCardSkeleton() {
  return (
    <Card className="h-56 animate-pulse p-4" aria-hidden="true">
      <div className="h-4 w-24 rounded bg-surface" />
      <div className="mt-4 h-3 w-full rounded bg-surface" />
      <div className="mt-2 h-3 w-2/3 rounded bg-surface" />
      <div className="mt-6 h-2 w-full rounded bg-surface" />
    </Card>
  )
}

export function RouteList() {
  const {
    hasTrip,
    plan,
    isLoading,
    isSlow,
    isRefreshing,
    error,
    retry,
    selectedRouteName,
    selectRoute,
    interval,
    setSampleInterval,
  } = useRouteList()

  if (!hasTrip) {
    return (
      <EmptyState title="No trip planned yet">
        Choose where you are going and press Plan routes to compare up to three routes.
      </EmptyState>
    )
  }

  return (
    <section aria-labelledby="routes-heading" className="flex flex-col gap-3">
      <div className="flex items-end justify-between gap-3">
        <h2 id="routes-heading" className="pb-6 text-sm font-semibold">
          Route options
        </h2>
        <div className="w-44">
          <SelectField
            id="sample-interval"
            label="Weather checkpoints"
            options={INTERVAL_OPTIONS}
            value={String(interval)}
            onChange={(event) => {
              setSampleInterval(Number(event.target.value) as SampleIntervalMiles)
            }}
          />
        </div>
      </div>

      <div className="min-h-5" aria-live="polite">
        {isRefreshing && <Spinner label="Updating checkpoints…" />}
      </div>

      {error && !plan && (
        <ErrorMessage title="Could not plan this trip" message={error.message} onRetry={retry} />
      )}

      {isLoading && (
        <>
          <Spinner label="Finding routes and checking the weather…" />
          {isSlow && (
            <p className="text-sm text-muted">
              Still working. The server sleeps when idle, so the first request can take up to a
              minute.
            </p>
          )}
          <RouteCardSkeleton />
          <RouteCardSkeleton />
          <RouteCardSkeleton />
        </>
      )}

      {plan && (
        <>
          {!plan.recommendation.isSafe && (
            <div
              role="alert"
              className="rounded-xl bg-red-700 p-3 text-sm font-semibold text-white"
            >
              No safe route for this departure. Consider leaving at another time.
            </div>
          )}
          {plan.notice && <p className="text-sm text-muted">{plan.notice}</p>}
          <ul className={`flex flex-col gap-3 ${isRefreshing ? 'opacity-60' : ''}`}>
            {plan.routes.map((route) => (
              <li key={route.name}>
                <RouteCard
                  route={route}
                  recommendation={plan.recommendation}
                  isSelected={route.name === selectedRouteName}
                  onSelect={() => {
                    selectRoute(route.name)
                  }}
                />
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
