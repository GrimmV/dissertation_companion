<script lang="ts">
	import { Heart, MessageCircle, Share, Ellipsis } from 'lucide-svelte';

	interface Props {
		name: string;
		date: string;
		content: string;
		likes?: number;
		comments?: number;
		shares?: number;
		isPotentialMisinformation?: boolean;
	}

	let {
		name,
		date,
		content,
		likes = 0,
		comments = 0,
		shares = 0,
		isPotentialMisinformation = false
	}: Props = $props();
	const initials = $derived(name.trim().split(/\s+/).slice(0, 2)
		.map(part => Array.from(part)[0]).join('').toUpperCase());
</script>

<div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-4 w-xl">
	<!-- Header with profile info -->
	<div class="flex items-center justify-between mb-3">
		<div class="flex items-center space-x-3">
			<span aria-hidden="true" class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-slate-200 text-sm font-semibold text-slate-700">
				{initials}
			</span>
			<div>
				<h3 class="font-semibold text-gray-900 text-sm">{name}</h3>
				<p class="text-xs text-gray-500">{date}</p>
				{#if isPotentialMisinformation}
					<div class="text-xs text-red-400 font-medium mt-1">
						⚠️ Potential Misinformation
					</div>
				{:else}
					<div class="text-xs text-green-400 font-medium mt-1">
						✅ Trustworthy Post
					</div>
				{/if}
			</div>
		</div>
		<button class="text-gray-400 hover:text-gray-600 transition-colors">
			<Ellipsis size={16} />
		</button>
	</div>

	<!-- Post content -->
	<div class="mb-4">
		<p class="text-gray-900 text-sm leading-relaxed">{content}</p>
	</div>

	<!-- Action buttons -->
	<div class="flex items-center justify-between pt-3 border-t border-gray-100">
		<button
			class="flex items-center space-x-2 text-gray-500 hover:text-red-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
			disabled
		>
			<Heart size={16} />
			<span class="text-sm">{likes}</span>
		</button>
		
		<button
			class="flex items-center space-x-2 text-gray-500 hover:text-blue-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
			disabled
		>
			<MessageCircle size={16} />
			<span class="text-sm">{comments}</span>
		</button>
		
		<button
			class="flex items-center space-x-2 text-gray-500 hover:text-green-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
			disabled
		>
			<Share size={16} />
			<span class="text-sm">{shares}</span>
		</button>
	</div>
</div>
