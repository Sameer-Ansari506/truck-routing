import { lazy, Suspense } from 'react'

import { Spinner } from '../ui/components/Spinner'
import { ForecastSlider } from '../ui/features/forecastSlider/ForecastSlider'
import { RouteList } from '../ui/features/routeList/RouteList'
import { TripForm } from '../ui/features/tripForm/TripForm'

const TripMap = lazy(() => import('../ui/features/tripMap/TripMap'))

function MapPlaceholder() {
  return (
    <div className="flex h-full w-full items-center justify-center bg-[#eef1f4]">
      <Spinner label="Loading map…" />
    </div>
  )
}

export function App() {
  return (
    <div className="flex min-h-full flex-col md:h-full md:flex-row">
      <main className="relative flex shrink-0 flex-col md:order-2 md:h-full md:flex-1">
        <div className="h-[50vh] min-h-72 md:h-full">
          <Suspense fallback={<MapPlaceholder />}>
            <TripMap />
          </Suspense>
        </div>
        <div className="px-3 pt-3 md:absolute md:bottom-8 md:left-1/2 md:w-[min(560px,calc(100%-24px))] md:-translate-x-1/2 md:p-0">
          <ForecastSlider />
        </div>
      </main>
      <aside className="flex flex-col gap-5 border-line bg-surface p-4 md:order-1 md:h-full md:w-[420px] md:shrink-0 md:overflow-y-auto md:border-r">
        <header>
          <h1 className="text-lg font-bold">Weather-Aware Truck Routing</h1>
          <p className="text-sm text-muted">
            Compare routes by weather risk at your arrival time, load weight and travel time.
          </p>
        </header>
        <TripForm />
        <RouteList />
      </aside>
    </div>
  )
}
