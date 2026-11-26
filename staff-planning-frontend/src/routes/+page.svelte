<script lang="ts">
  import { RecommendationFlow } from "$lib";
  import type { CompletedAssignment, Recommendation } from "$lib/types";

  let completed = $state<CompletedAssignment[]>([]);
  // The timed tasks follow the saved scenario sequence, regardless of the participant's choice.
  const ma_assignments = $derived(completed.map(row => row.maId));
  const klient_assignments = $derived(completed.map(row => row.primaryClientId));

  function recordAssignment(row: CompletedAssignment) {
    completed = [...completed, row];
  }

  let recommendations = $state<Recommendation[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let replayEnded = $state(false);

  async function loadRecommendations(unavailable_mas: string[], unavailable_clients: string[], signal: AbortSignal) {
    loading = true;
    error = null;
    replayEnded = false;
    try {
      const res = await fetch('/api/recommendations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ unavailable_mas, unavailable_clients }),
        signal,
      });
      if (res.status === 204) {
        recommendations = [];
        replayEnded = true;
        return;
      }
      if (!res.ok) {
        throw new Error(res.status === 404
          ? 'Für diesen Planungsstand ist kein gespeicherter Plan verfügbar.'
          : 'Der Planungsdienst ist nicht erreichbar.');
      }
      recommendations = await res.json();
    } catch (cause) {
      if (signal.aborted) return;
      recommendations = [];
      error = cause instanceof Error ? cause.message : 'Der Planungsdienst ist nicht erreichbar.';
    } finally {
      if (!signal.aborted) loading = false;
    }
  }

  $effect(() => {
    const request = new AbortController();
    loadRecommendations(ma_assignments, klient_assignments, request.signal);
    return () => request.abort();
  });
</script>

<main class="min-h-screen bg-base-200 flex flex-col items-center justify-center p-4">
  <div role="tablist" class="tabs tabs-box w-full">
    <input
      type="radio"
      name="recommendation_tabs"
      role="tab"
      class="tab"
      aria-label="Standard"
      checked
    />
    <div role="tabpanel" class="tab-content bg-base-100 border-base-300 rounded-box p-6 w-full">
      <RecommendationFlow
        {recommendations}
        useLLM={false}
        {replayEnded}
        onAssign={recordAssignment}
        {completed}
        {ma_assignments}
        {klient_assignments}
        {loading}
        {error}
      />
    </div>

    <input
      type="radio"
      name="recommendation_tabs"
      role="tab"
      class="tab"
      aria-label="Co-Pilot"
    />
    <div role="tabpanel" class="tab-content bg-base-100 border-base-300 rounded-box p-6 w-full">
      <RecommendationFlow
        {recommendations}
        useLLM={true}
        {replayEnded}
        onAssign={recordAssignment}
        {completed}
        {ma_assignments}
        {klient_assignments}
        {loading}
        {error}
      />
    </div>
  </div>
</main>
