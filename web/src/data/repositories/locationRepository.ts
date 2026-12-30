import type { LocationOption, LocationSearchResponse } from '../models/location'
import { apiClient } from '../network/apiClient'

export const locationRepository = {
  async search(query: string, signal?: AbortSignal): Promise<LocationOption[]> {
    const response = await apiClient.get<LocationSearchResponse>('/locations', { query }, signal)
    return response.results
  },
}
