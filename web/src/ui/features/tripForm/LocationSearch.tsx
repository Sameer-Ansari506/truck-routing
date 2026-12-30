import { type KeyboardEvent, useId, useState } from 'react'

import type { LocationOption } from '../../../data/models/location'
import { FieldLabel } from '../../components/FieldLabel'
import { FIELD_CLASSES, fieldBorder } from '../../components/fieldStyles'
import { useLocationSearch } from './hooks/useLocationSearch'

interface LocationSearchProps {
  id: string
  label: string
  value: LocationOption | null
  error?: string | undefined
  onChange: (location: LocationOption | null) => void
}

export function LocationSearch({ id, label, value, error, onChange }: LocationSearchProps) {
  const [text, setText] = useState(value?.label ?? '')
  const [isTyping, setIsTyping] = useState(false)
  const [activeIndex, setActiveIndex] = useState(0)
  const listId = useId()
  const { suggestions, isSearching, error: searchError } = useLocationSearch(text, isTyping)
  const isOpen = isTyping && suggestions.length > 0

  function choose(location: LocationOption) {
    setText(location.label)
    setIsTyping(false)
    onChange(location)
  }

  function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (!isOpen) return
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setActiveIndex((index) => (index + 1) % suggestions.length)
    } else if (event.key === 'ArrowUp') {
      event.preventDefault()
      setActiveIndex((index) => (index - 1 + suggestions.length) % suggestions.length)
    } else if (event.key === 'Enter') {
      const suggestion = suggestions[activeIndex]
      if (suggestion) {
        event.preventDefault()
        choose(suggestion)
      }
    } else if (event.key === 'Escape') {
      setIsTyping(false)
    }
  }

  const hint = isSearching ? 'Searching…' : (searchError ?? undefined)

  return (
    <FieldLabel htmlFor={id} label={label} error={error} hint={hint}>
      <div className="relative">
        <input
          id={id}
          type="text"
          role="combobox"
          autoComplete="off"
          placeholder="City or address"
          aria-expanded={isOpen}
          aria-controls={listId}
          aria-autocomplete="list"
          aria-activedescendant={isOpen ? `${listId}-${activeIndex}` : undefined}
          aria-invalid={error ? true : undefined}
          aria-describedby={`${id}-message`}
          className={`${FIELD_CLASSES} ${fieldBorder(Boolean(error))}`}
          value={text}
          onChange={(event) => {
            setText(event.target.value)
            setIsTyping(true)
            setActiveIndex(0)
            if (value) onChange(null)
          }}
          onKeyDown={handleKeyDown}
          onBlur={() => {
            setIsTyping(false)
          }}
        />
        {isOpen && (
          <ul
            id={listId}
            role="listbox"
            className="absolute z-20 mt-1 max-h-64 w-full overflow-auto rounded-lg border border-line bg-white py-1 shadow-lg"
          >
            {suggestions.map((suggestion, index) => (
              <li
                key={`${suggestion.label}-${suggestion.latitude}-${suggestion.longitude}`}
                id={`${listId}-${index}`}
                role="option"
                aria-selected={index === activeIndex}
                className={`cursor-pointer px-3 py-2 text-sm ${index === activeIndex ? 'bg-surface' : ''}`}
                onMouseDown={(event) => {
                  event.preventDefault()
                  choose(suggestion)
                }}
                onMouseEnter={() => {
                  setActiveIndex(index)
                }}
              >
                {suggestion.label}
              </li>
            ))}
          </ul>
        )}
      </div>
    </FieldLabel>
  )
}
