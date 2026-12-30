const dateTimeFormat = new Intl.DateTimeFormat(undefined, {
  weekday: 'short',
  month: 'short',
  day: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
  timeZoneName: 'short',
})

const numberFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 1 })
const wholeNumberFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 0 })

export function formatDateTime(iso: string): string {
  return dateTimeFormat.format(new Date(iso))
}

export function formatDuration(totalSeconds: number): string {
  const totalMinutes = Math.round(totalSeconds / 60)
  const hours = Math.floor(totalMinutes / 60)
  const minutes = totalMinutes % 60
  if (hours === 0) return `${minutes} min`
  return minutes === 0 ? `${hours} h` : `${hours} h ${minutes} min`
}

export function formatMiles(miles: number): string {
  return `${numberFormat.format(miles)} mi`
}

export function formatPounds(pounds: number): string {
  return `${wholeNumberFormat.format(pounds)} lb`
}

export function formatWind(mph: number): string {
  return `${wholeNumberFormat.format(mph)} mph`
}

export function formatPrecipitation(inchesPerHour: number): string {
  return `${inchesPerHour.toFixed(2)} in/hr`
}

/** Value for a datetime-local input, in the browser's time zone. */
export function toLocalInputValue(date: Date): string {
  const pad = (value: number) => String(value).padStart(2, '0')
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` +
    `T${pad(date.getHours())}:${pad(date.getMinutes())}`
  )
}

/** ISO 8601 with the browser's offset, e.g. 2027-01-05T14:00:00-06:00. */
export function toIsoWithOffset(date: Date): string {
  const pad = (value: number) => String(Math.floor(Math.abs(value))).padStart(2, '0')
  const offsetMinutes = -date.getTimezoneOffset()
  const sign = offsetMinutes >= 0 ? '+' : '-'
  const offset = `${sign}${pad(offsetMinutes / 60)}:${pad(offsetMinutes % 60)}`
  return `${toLocalInputValue(date)}:00${offset}`
}
