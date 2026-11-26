<script lang="ts">
	import Interview from '$lib/Main/Interview.svelte';
	import Login from '$lib/Login/Login.svelte';
	let { data, form } = $props();
</script>

<svelte:head><title>Misinformation interview</title></svelte:head>

{#if data.interview}
	{#key data.interview.session}
		<Interview username={data.interview.username} session={data.interview.session} />
	{/key}
{:else}
	<Login {form} />
{/if}
