<script lang="ts">
import '../app.css';
import { Toaster } from 'svelte-sonner';

let { children, data } = $props();
</script>

<svelte:head>
</svelte:head>

<main>
	{@render children?.()}
</main>

<Toaster />
