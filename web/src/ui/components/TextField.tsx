import type { InputHTMLAttributes } from 'react'

import { FieldLabel } from './FieldLabel'
import { FIELD_CLASSES, fieldBorder } from './fieldStyles'

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string
  label: string
  error?: string | undefined
  hint?: string | undefined
}

export function TextField({ id, label, error, hint, className = '', ...props }: TextFieldProps) {
  return (
    <FieldLabel htmlFor={id} label={label} error={error} hint={hint}>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={`${id}-message`}
        className={`${FIELD_CLASSES} ${fieldBorder(Boolean(error))} ${className}`}
        {...props}
      />
    </FieldLabel>
  )
}
