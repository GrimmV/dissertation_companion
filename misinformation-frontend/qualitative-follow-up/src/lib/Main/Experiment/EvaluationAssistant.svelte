<script lang="ts">
	import {
		Shield,
		Brain,
		CircleCheckBig,
		TriangleAlert,
		ChartColumn,
		CircleX,
		BookX,
		BookCheck
	} from 'lucide-svelte';
	import DataVisualizationCarousel from './DataVisualizationCarousel.svelte';
	import type { EvaluationData } from '$lib';
	import type { VisualizationData } from '$lib';
	import ChatButton from '$lib/Chat/ChatButton.svelte';
	import { uploadClicks } from '$lib';
	import type { Feature } from './Features.svelte';

	interface Props {
		modelPrediction: true | false;
		evaluationData: EvaluationData;
		showVisualizations?: boolean;
		username?: string;
		features: Record<string, Feature>;
	}

	let {
		modelPrediction = true,
		evaluationData,
		showVisualizations = false,
		username,
		features
	}: Props = $props();

	// State for showing detailed analysis
	let showDetailedAnalysis = $state(false);

	// Computed values
	let trustColor = $derived(evaluationData.trustScore === 'High' ? 'green' : 'orange');
	let TrustIcon = $derived(evaluationData.trustScore === 'High' ? CircleCheckBig : CircleX);

	// Model prediction icon and color
	let ModelIcon = $derived(modelPrediction ? BookCheck : BookX);
	let modelColor = $derived(modelPrediction ? 'green' : 'red');

	let toggleDetailedAnalysis = () => {
		uploadClicks({
			action: 'toggle_detailed_analysis',
			username: username ?? '',
			datetime: new Date(),
			content: {
				showDetailedAnalysis: !showDetailedAnalysis,
				postId: evaluationData.id
			}
		});
		showDetailedAnalysis = !showDetailedAnalysis;
	};
	let toggleVisualizations = () => {
		uploadClicks({
			action: 'toggle_visualizations',
			username: username ?? '',
			datetime: new Date(),
			content: {
				showVisualizations: !showVisualizations,
				postId: evaluationData.id
			}
		});
		showVisualizations = !showVisualizations;
	};
</script>

<div class="mx-auto mb-4 w-2xl rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
	<!-- Header -->
	<div class="mb-4 flex items-center justify-between">
		<div class="flex items-center space-x-3">
			<div class="rounded-lg bg-blue-100 p-2">
				<Shield class="h-6 w-6 text-blue-600" />
			</div>
			<div>
				<h3 class="text-lg font-semibold text-gray-900">Evaluation Assistant</h3>
				<p class="text-sm text-gray-500">AI-powered content analysis</p>
			</div>
		</div>
	</div>

	<div class="mb-6">
		<div class="flex items-center space-x-2">
			<ModelIcon class="h-5 w-5 text-{modelColor}-600" />
			<h4 class="font-medium text-gray-900">
				{modelPrediction
					? 'The post is flagged as trustworthy'
					: 'The post is flagged as misinformation'}
			</h4>
		</div>
	</div>

	<!-- Trust Assessment -->
	<div class="mb-6">
		<div class="mb-3 flex items-center justify-between">
			<div class="flex items-center space-x-2">
				<TrustIcon class="h-5 w-5 text-{trustColor}-600" />
				<h4 class="font-medium text-gray-900">Trust Assessment - How trustworthy is the AI flag</h4>
			</div>
		</div>

		<!-- Progress bar with sub-bars -->
		<div class="space-y-3">
			<div class="flex space-x-1">
				<!-- Low Trust Bar -->
				<div class="flex-1">
					<div
						class="h-2 rounded-full {evaluationData.trustScore === 'Low'
							? 'bg-orange-500'
							: 'bg-gray-200'} transition-all duration-300"
					></div>
					<div class="mt-1 text-center">
						<span
							class="text-xs font-medium {evaluationData.trustScore === 'Low'
								? 'text-orange-600'
								: 'text-gray-500'}">Low</span
						>
					</div>
				</div>

				<!-- High Trust Bar -->
				<div class="flex-1">
					<div
						class="h-2 rounded-full {evaluationData.trustScore === 'High'
							? 'bg-green-500'
							: 'bg-gray-200'} transition-all duration-300"
					></div>
					<div class="mt-1 text-center">
						<span
							class="text-xs font-medium {evaluationData.trustScore === 'High'
								? 'text-green-600'
								: 'text-gray-500'}">High</span
						>
					</div>
				</div>
			</div>
		</div>
	</div>
	<div class="space-y-4 border-t border-gray-100 pt-4">
		<div class="rounded-lg border border-blue-200 bg-blue-50 p-4">
			<button
				class="flex w-full items-center justify-between text-left"
				onclick={toggleDetailedAnalysis}
			>
				<div class="flex items-center space-x-2">
					<Brain class="h-5 w-5 text-blue-600" />
					<h5 class="font-medium text-gray-900">Analysis Rationale</h5>
				</div>
				<span class="text-sm font-medium text-blue-600">
					Show {showDetailedAnalysis ? 'Rationale' : 'Details'}
				</span>
			</button>

			<div class="mt-4 space-y-4">
				<p class="text-sm leading-relaxed text-gray-700">
					{showDetailedAnalysis ? evaluationData.detailedAnalysis : evaluationData.rationale}
				</p>
				<div class="flex justify-end">
					<ChatButton
						username={username ?? ''}
						context={JSON.stringify({
							rationale: evaluationData.rationale,
							detailedAnalysis: evaluationData.detailedAnalysis,
							explanations: evaluationData.visualizations.visualizations.map((visualization) => {
								return {
									title: visualization.title,
									description: visualization.description
								};
							})
						})}
					/>
				</div>
			</div>
		</div>
		{#if evaluationData?.visualizations?.visualizations?.length > 0}
			<div class="rounded-lg border border-amber-200 bg-amber-50 p-4">
				<button
					class="flex w-full items-center justify-between text-left"
					onclick={toggleVisualizations}
				>
					<div class="flex items-center space-x-2">
						<ChartColumn class="h-5 w-5 text-blue-600" />
						<h5 class="font-medium text-gray-900">Explanations</h5>
					</div>
					<span class="text-sm font-medium text-blue-600">
						{showVisualizations ? 'Hide' : 'Show'} Explanations
					</span>
				</button>
				<!-- Data Visualizations -->
				{#if showVisualizations}
					<DataVisualizationCarousel
						visualizations={evaluationData.visualizations.visualizations as VisualizationData[]}
						username={username ?? ''}
						features={features}
					/>
				{/if}
			</div>
		{/if}
	</div>
</div>
