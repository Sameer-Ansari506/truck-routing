import { RISK_STYLES_BY_SCORE } from '../../theme/risk'

export function MapLegend() {
  return (
    <div className="rounded-lg border border-line bg-white/95 p-1.5 text-[11px] shadow-sm md:p-2 md:text-xs">
      <p className="mb-1 font-semibold">Weather risk</p>
      <ul className="flex flex-col gap-0.5">
        {RISK_STYLES_BY_SCORE.map((style) => (
          <li key={style.key} className="flex items-center gap-2">
            <span
              aria-hidden="true"
              className="size-2.5 rounded-sm md:size-3"
              style={{ backgroundColor: style.color }}
            />
            {style.label}
          </li>
        ))}
      </ul>
      <p className="mt-1 hidden max-w-36 text-[11px] leading-tight text-muted md:block">
        Dots: weather at the truck&apos;s ETA. Squares: forecast at the slider time.
      </p>
    </div>
  )
}
