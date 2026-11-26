import type { Recommendation } from '$lib/types';
import { backendUrl } from '$lib/backend';
import { error } from '@sveltejs/kit';

export interface RecommendationRequestBody {
  unavailable_mas?: string[];
  unavailable_clients?: string[];
}

export async function fetchRecommendations(
  body: RecommendationRequestBody = {}
): Promise<Recommendation[] | null> {
  const response = await fetch(backendUrl('/recommendations'), {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(body)
  });

  if (response.status === 204) return null;
  if (!response.ok) {
    error(response.status, response.status === 404
      ? 'Für diesen Planungsstand ist kein gespeicherter Plan verfügbar.'
      : 'Der Planungsdienst konnte die Empfehlungen nicht laden.');
  }

  const data = (await response.json()) as Recommendation[];
  return data;
}

