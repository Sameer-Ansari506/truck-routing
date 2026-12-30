import { useQuery } from '@tanstack/react-query'

import { LOCATION_SEARCH_DEBOUNCE_MS, MIN_LOCATION_QUERY_LENGTH } from '../../../../core/constants'
import { useDebouncedValue } from '../../../../core/useDebouncedValue'
import { locationRepository } from '../../../../data/repositories/locationRepository'

const ONE_DAY_MS = 24 * 60 * 60 * 1000

export function useLocationSearch(text: string, isTyping: boolean) {
  const query = useDebouncedValue(text.trim(), LOCATION_SEARCH_DEBOUNCE_MS)
  const enabled = isTyping && query.length >= MIN_LOCATION_QUERY_LENGTH
  const result = useQuery({
    queryKey: ['locations', query.toLowerCase()],
    queryFn: ({ signal }) => locationRepository.search(query, signal),
    enabled,
    staleTime: ONE_DAY_MS,
  })
  return {
    suggestions: enabled ? (result.data ?? []) : [],
    isSearching: enabled && result.isFetching,
    error: enabled && result.error ? result.error.message : null,
  }
}
