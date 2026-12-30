interface SpinnerProps {
  label: string
  tone?: 'muted' | 'inverse'
}

const TONE_CLASSES = {
  muted: { text: 'text-muted', ring: 'border-line border-t-accent' },
  inverse: { text: 'text-white', ring: 'border-white/40 border-t-white' },
} as const

export function Spinner({ label, tone = 'muted' }: SpinnerProps) {
  const classes = TONE_CLASSES[tone]
  return (
    <span role="status" className={`inline-flex items-center gap-2 text-sm ${classes.text}`}>
      <span
        aria-hidden="true"
        className={`size-4 animate-spin rounded-full border-2 ${classes.ring}`}
      />
      {label}
    </span>
  )
}
