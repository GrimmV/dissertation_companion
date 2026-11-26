import { backendUrl } from '$lib/backend';

// Generic API error class
export class ApiError extends Error {
	constructor(
		message: string,
		public status?: number,
		public response?: Response
	) {
		super(message);
		this.name = 'ApiError';
	}
}

// Generic fetch wrapper with error handling
async function apiRequest<T>(
	url: string,
	options: RequestInit = {}
): Promise<T> {
	try {
		const response = await fetch(url, {
			headers: {
				'Content-Type': 'application/json',
				...options.headers,
			},
			...options,
		});

		if (!response.ok) {
			const body = await response.json().catch(() => null);
			throw new ApiError(
				body?.error || `API request failed: ${response.status} ${response.statusText}`,
				response.status,
				response
			);
		}

		return await response.json();
	} catch (error) {
		if (error instanceof ApiError) {
			throw error;
		}
		throw new ApiError(`Network error: ${error instanceof Error ? error.message : 'Unknown error'}`);
	}
}

export interface OpenAIResponse {
	response: string;
}

export async function fetchOpenAI(prompt: string): Promise<OpenAIResponse> {
	const url = backendUrl('/api/v1/chat').href;
	return apiRequest<OpenAIResponse>(url, {
		method: 'POST',
		body: JSON.stringify({ prompt: prompt }),
	});
}
