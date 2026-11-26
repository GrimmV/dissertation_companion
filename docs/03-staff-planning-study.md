# Run the staff-planning user study

The planner chooses among replacement assignments under time pressure. **Standard** shows before-and-after planning data. **Co-Pilot** adds an assessment, an explanation and summaries that expand into the same underlying data. The dissertation shows the candidate card in Figure 8.2 and the review panels in Figures 8.3–8.7. The [study frontend](../staff-planning-frontend) and [study backend](../staff-planning-backend/planner-study) can replay the bundled cases locally.

![The planner interface uses the study API to display changes between saved baseline and alternative plans alongside the matching assessment.](figures/staff-planning-architecture.png)

## Start the planner

Follow the [installation instructions](../README.md) for uv, Python 3.11, Node.js 24 and npm. Start each terminal at the checkout root. If you ran the previous planner, stop both servers with Ctrl+C, then run both command blocks. Run `npm ci` again so the frontend uses the restored application's lockfile.

**Terminal 1 — Flask backend**

```sh
cd staff-planning-backend/planner-study
uv sync --locked
uv run --locked python -B api.py
```

Opening `http://127.0.0.1:8080/` should return `{"status":"ok"}`. Replay uses `STAFF_CACHE_ONLY=1` and the bundled data by default. If you previously generated new plans, start in a fresh terminal and check that the backend's local `.env` points to the bundled directories. The [backend template](../staff-planning-backend/planner-study/.env.example) lists their defaults.

**Terminal 2 — SvelteKit frontend (PowerShell)**

```powershell
cd staff-planning-frontend
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci --no-audit --no-fund
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

On macOS or Linux use the following in terminal 2.

```sh
cd staff-planning-frontend
cp -n .env.example .env
npm ci --no-audit --no-fund
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Set `PUBLIC_API_URL=http://127.0.0.1:8080` in `staff-planning-frontend/.env`. The [frontend template](../staff-planning-frontend/.env.example) also sets `PUBLIC_FIREBASE_DATABASE_URL=` to keep interaction recording off. The lockfile pins Svelte 5.53.12, SvelteKit 2.55.0, Vite 7.3.1 and daisyUI 5.5.18.

## Run a session

Open **http://127.0.0.1:5173/**. The first screen shows **Standard** and **Co-Pilot** tabs, a timer, assignment progress and a collapsed **Empfehlung** card.

1. Select the tab for the task before starting the timer. In the study each participant made six decisions, three per condition, with up to three minutes per decision. Set **Min** to **3** and **Sek** to **0**, then choose **Timer starten**. For an untimed walkthrough, click **Empfehlung** to expand the card.
2. Inspect the worker and client panels. Select one of the three candidates under **Alternativen**, then click **Zuordnung prüfen** and **Weiter**. The backend compares the saved baseline with the plan that assigns this worker to the selected client.
3. In **Standard**, inspect the raw statistics and before-and-after assignment tables. In **Co-Pilot**, read the saved assessment, use **Zeige mehr** for more explanation, or expand **Statistik & Änderungen** and **Zuordnungen Vorher/Nachher** for summaries and details.
4. Choose **Zuordnung annehmen** to record the displayed choice and advance. Accepting the primary recommendation directly is also possible. If the timer expires, use the selection dialog to finish the task.

Both tabs share progress. The accepted client appears in the completed list. For the next timed task the replay follows the original primary-assignment sequence regardless of the alternative selected. The bundle covers eight stages with three reviewable alternatives each. Stop after six decisions for the study procedure. Refresh the page to return to the first stage with empty session progress.

## What the session reads

Paths are relative to `staff-planning-backend/planner-study/`.

| Path | Role |
|---|---|
| `cache/<sha256>.json` | 32 saved plans, comprising eight stage baselines and 24 plans with a forced assignment. A plan contains `mas`, `clients` and `assignment_info`. The key hashes the two exclusion lists and the forced pair. |
| `cache_llm/<sha256>.json` | 24 matching assessments containing the score, explanation and summaries. The key hashes the formatted plan difference and worker data. |
| `data/name_mappings.json`, `data/school_name_mappings.json` | Maps study IDs to the display names used in comparisons. |

The frontend requests recommendations through `POST /recommendations`. Reviewing an alternative calls `POST /retrieve_diff` with the employee, client and preceding exclusions. The Flask service computes the comparison from the two saved plans and retrieves the matching assessment. These interactions need no model service or API key.

**Optional live chat.** The Co-Pilot’s **Ask** control sends a question and the displayed case context to `/api/v1/chat`. To enable it, copy the backend template to `staff-planning-backend/planner-study/.env`, set `STAFF_ENABLE_CHAT=1`, `MODEL_NAME=Qwen3.6-27B`, `OPENAI_BASE_URL=http://<your-model-host>:<port>/v1` and `OPENAI_API_KEY=<your-service-token>`, then restart Flask. The endpoint must serve that model through OpenAI-compatible Chat Completions. The code leaves sampling and thinking settings to the service. `STAFF_ENABLE_CHAT=0` is the default.

**Optional interaction recording.** Set `PUBLIC_FIREBASE_DATABASE_URL` in `staff-planning-frontend/.env` to your Firebase Realtime Database collection URL and restart the frontend. The browser posts interaction records there. Leave the value empty for local replay.

## Compute a new study plan and assessment

The solver needs the recorded roster, schedules, service dates, travel distances, experience counts and mapped display names. These are supplied under [technical-evaluation/data](../staff-planning-backend/technical-evaluation/data). The solver reads `ma.json`, `klient.json`, `vertretungsfall_all.json`, `dist_ma_sch.json`, `experience_log.json` and both name maps. The names module can create new pseudonyms for missing IDs, which also changes the model inputs and cache keys.

To compute in a new private workspace, stop the previous backend. From `planner-study/` run the following PowerShell commands. Use a new directory for each independent run so no previous cache entry can be reused.

```powershell
$runDir = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ('fresh-plan-' + [guid]::NewGuid().ToString('N')))
Copy-Item -Recurse ../technical-evaluation/data $runDir.FullName
$env:STAFF_DATA_DIR = Join-Path $runDir.FullName 'data'
$env:STAFF_PLAN_CACHE = Join-Path $runDir.FullName 'plans'
$env:STAFF_ASSESSMENT_CACHE = Join-Path $runDir.FullName 'assessments'
$env:STAFF_CACHE_ONLY = '0'
uv run --locked python -B api.py
```

Opening the planner now computes the baseline with the default service date, March 21, 2025. Opening the review for an alternative computes its forced plan and comparison. To finish the comparison with a newly generated assessment, configure the model and trace services below before starting the backend. To run just the two optimization steps and a diff, run the environment setup above with a new directory, then use the following command in place of the final `api.py` command. It runs entirely locally.

```sh
uv run --locked python -c "from get_recommendations import get_recommendations, prepare_output; from calculate_diff import calculate_diff; plan = get_recommendations([], []); row = next(r for r in prepare_output(plan) if r['alternativeKlienten']); diff, workers = calculate_diff(add_ma=row['mitarbeiter']['id'], add_client=row['alternativeKlienten'][0]['id'], unavailable_clients=[], unavailable_mas=[]); print(sorted(diff))"
```

The solver reads priority categories from its configuration. Set `STAFF_HIGH_PRIORITY_CATEGORY` and `STAFF_MEDIUM_PRIORITY_CATEGORY` to override them.
 
For a new statistics summary, assignment summary and final assessment, the backend requests `gpt-5.4` through Instructor and OpenAI Chat Completions with Pydantic response schemas. Set `OPENAI_API_KEY` and, for an OpenAI-compatible service, its `OPENAI_BASE_URL` (for example `http://127.0.0.1:8000/v1`). Set `PHOENIX_COLLECTOR_ENDPOINT` to the root URL of your trace collector with a trailing slash, for example `http://127.0.0.1:6006/`. The backend appends `v1/traces`. Configure services authorized to receive planning data.
