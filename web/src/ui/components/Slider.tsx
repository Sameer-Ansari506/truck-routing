import type { InputHTMLAttributes } from 'react'

interface SliderProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'onChange' | 'type'> {
  id: string
  value: number
  min: number
  max: number
  valueText: string
  onValueChange: (value: number) => void
}

export function Slider({ value, valueText, onValueChange, className = '', ...props }: SliderProps) {
  return (
    <input
      type="range"
      value={value}
      aria-valuetext={valueText}
      onChange={(event) => {
        onValueChange(Number(event.target.value))
      }}
      className={`h-2 w-full cursor-pointer accent-accent ${className}`}
      {...props}
    />
  )
}
