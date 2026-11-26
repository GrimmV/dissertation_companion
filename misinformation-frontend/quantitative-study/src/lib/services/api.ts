import type { PostVisualizationData } from '$lib/assets/visualizationData';
import type { Feature } from '$lib/Main/Experiment/Features.svelte';
import {
	PUBLIC_BASE_URL, PUBLIC_PORT, PUBLIC_API_ENDPOINT_POSTS,
	PUBLIC_API_ENDPOINT_EVALS, PUBLIC_API_ENDPOINT_CHAT
} from '$env/static/public';

async function request<T>(endpoint: string, payload?: object): Promise<T> {
	const options = payload ? {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload)
	} : {};
	const response = await fetch(PUBLIC_BASE_URL + PUBLIC_PORT + endpoint, options);
	if (!response.ok) throw new Error('Study service returned HTTP ' + response.status);
	return response.json();
}

export interface SocialMediaPost {
	id: number;
	name: string;
	profileImage: string;
	date: string;
	content: string;
	likes: number;
	comments: number;
	shares: number;
	isFakeNews: boolean;
	category?: string;
	features: Record<string, Feature>;
}

export interface EvaluationData {
	id: number;
	trustScore: 'Low' | 'High';
	rationale: string;
	detailedAnalysis: string;
	visualizations: PostVisualizationData;
}

export interface OpenAIResponse { response: string }

let posts: Promise<SocialMediaPost[]> | undefined;
const assessments = new Map<number, Promise<EvaluationData | undefined>>();

export function getSamplePosts(): Promise<SocialMediaPost[]> {
	posts ??= request<{ posts: SocialMediaPost[] }>(PUBLIC_API_ENDPOINT_POSTS)
		.then(data => data.posts)
		.catch(error => { posts = undefined; throw error; });
	return posts;
}

export function getEvaluationDataById(id: number): Promise<EvaluationData | undefined> {
	const cached = assessments.get(id);
	if (cached) return cached;

	const response = request<{ evaluation_data: EvaluationData[] }>(
		PUBLIC_API_ENDPOINT_EVALS, { datapoint_ids: [id] }
	).then(data => data.evaluation_data.find(item => item.id === id))
		.catch(error => { assessments.delete(id); throw error; });
	assessments.set(id, response);
	return response;
}

export function fetchOpenAI(prompt: string, username: string): Promise<OpenAIResponse> {
	return request(PUBLIC_API_ENDPOINT_CHAT, { prompt, username });
}
