import { formatDateTime } from '../../../core/formatters'
import { Slider } from '../../components/Slider'
import { Spinner } from '../../components/Spinner'
import { useForecastSlider } from './hooks/useForecastSlider'

export function ForecastSlider() {
  const { hasTrip, hour, maxHour, hourTime, isLoading, error, retry, setHour } = useForecastSlider()
  if (!hasTrip) return null

  const timeLabel = hourTime ? formatDateTime(hourTime) : '—'
  const valueText = `${timeLabel}, ${hour} hours after departure`

  return (
    <div className="rounded-xl border border-line bg-white/95 p-3 shadow-md backdrop-blur">
      <div className="flex items-center justify-between gap-3">
        <label
          htmlFor="forecast-hour"
          className="text-xs font-semibold tracking-wide text-muted uppercase"
        >
          Corridor forecast
        </label>
        <div className="min-h-5 text-right text-sm" aria-live="polite">
          {isLoading ? (
            <Spinner label="Loading forecast…" />
          ) : error ? (
            <button type="button" className="text-red-700 underline" onClick={retry}>
              Forecast unavailable. Retry
            </button>
          ) : (
            <span className="font-semibold tabular-nums">
              {timeLabel} <span className="font-normal text-muted">(+{hour} h)</span>
            </span>
          )}
        </div>
      </div>
      <Slider
        id="forecast-hour"
        className="mt-2"
        min={0}
        max={maxHour}
        step={1}
        value={hour}
        valueText={valueText}
        disabled={!hourTime}
        onValueChange={setHour}
      />
      <div className="mt-1 flex justify-between text-[11px] text-muted" aria-hidden="true">
        <span>Departure</span>
        <span>+24 h</span>
        <span>+48 h</span>
      </div>
    </div>
  )
}
