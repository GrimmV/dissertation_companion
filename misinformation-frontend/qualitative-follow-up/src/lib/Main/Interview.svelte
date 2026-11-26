<script lang="ts">
	import { onMount } from 'svelte';
	import PostAnalysisContainer from './Experiment/PostAnalysisContainer.svelte';

	let { username, session }: { username: string; session: string } = $props();
	const caseIds = [34, 26];
	const progressKey = 'misinformation.qualitative.progress';
	let index = $state(0);
	let ready = $state(false);

	onMount(() => {
		try {
			const saved = JSON.parse(sessionStorage.getItem(progressKey) ?? 'null');
			if (saved?.session === session && Number.isInteger(saved.index)
				&& saved.index >= 0 && saved.index <= caseIds.length) {
				index = saved.index;
			} else {
				sessionStorage.removeItem(progressKey);
			}
		} catch { /* Continue when browser storage is unavailable. */ }
		ready = true;
	});

	function advance() {
		index++;
		try { sessionStorage.setItem(progressKey, JSON.stringify({ session, index })); } catch {}
	}

	function clearProgress() {
		try { sessionStorage.removeItem(progressKey); } catch {}
	}
</script>

<div class="min-h-screen bg-gray-100 px-4 py-4">
	<header class="mx-auto mb-4 flex max-w-7xl items-center justify-between">
		<h1 class="text-xl font-semibold">Misinformation interview</h1>
		<form method="POST" action="?/restart" onsubmit={clearProgress}>
			<button class="rounded-md border border-slate-400 bg-white px-4 py-2 text-slate-800">Start a new session</button>
		</form>
	</header>
	{#if ready}
		{#if index < caseIds.length}
			<p class="mx-auto mb-4 max-w-7xl text-slate-600">Case {index + 1} of {caseIds.length}</p>
			{#key index}
				<PostAnalysisContainer postIds={[caseIds[index]]} onComplete={advance} {username} />
			{/key}
		{:else}
			<div class="mx-auto max-w-xl rounded-lg bg-white p-8">
				<h2 class="text-2xl font-semibold">Interview complete</h2>
				<p class="mt-2">Thank you for assessing both posts.</p>
			</div>
		{/if}
	{/if}
</div>
