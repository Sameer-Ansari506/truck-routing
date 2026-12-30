import type { ReactNode } from 'react'

interface FieldLabelProps {
  htmlFor: string
  label: string
  error?: string | undefined
  hint?: string | undefined
  children: ReactNode
}

export function FieldLabel({ htmlFor, label, error, hint, children }: FieldLabelProps) {
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={htmlFor} className="text-xs font-semibold tracking-wide text-muted uppercase">
        {label}
      </label>
      {children}
      <p
        id={`${htmlFor}-message`}
        className={`min-h-4 text-xs ${error ? 'text-red-700' : 'text-muted'}`}
      >
        {error ?? hint}
      </p>
    </div>
  )
}
