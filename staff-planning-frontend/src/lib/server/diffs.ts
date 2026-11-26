import type { DiffsResponse } from '$lib/types';
import { backendUrl } from '$lib/backend';
import { error } from '@sveltejs/kit';

export interface DiffsRequestBody {
  add_client?: string;
  add_ma?: string;
  unavailable_mas?: string[];
  unavailable_clients?: string[];
}

export async function fetchDiffs(
  body: DiffsRequestBody = {}
): Promise<DiffsResponse> {
  const response = await fetch(backendUrl('/retrieve_diff'), {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body)
  });

  if (!response.ok) {
    error(response.status, response.status === 404
      ? 'Für diese Alternative ist kein gespeicherter Vergleich verfügbar.'
      : 'Der Planungsdienst konnte den Vergleich nicht laden.');
  }

  const data = (await response.json()) as DiffsResponse;
  return data;
}

