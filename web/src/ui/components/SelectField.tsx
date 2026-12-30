import type { SelectHTMLAttributes } from 'react'

import { FieldLabel } from './FieldLabel'
import { FIELD_CLASSES, fieldBorder } from './fieldStyles'

interface SelectOption {
  value: string
  label: string
}

interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  id: string
  label: string
  options: readonly SelectOption[]
}

export function SelectField({ id, label, options, className = '', ...props }: SelectFieldProps) {
  return (
    <FieldLabel htmlFor={id} label={label}>
      <select
        id={id}
        className={`${FIELD_CLASSES} ${fieldBorder(false)} ${className}`}
        aria-describedby={`${id}-message`}
        {...props}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </FieldLabel>
  )
}
