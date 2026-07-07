import { getJson } from './api'

export async function getSettings(): Promise<Record<string, unknown>> {
  return getJson('/api/settings')
}
