# Run the staff-planning technical evaluation

The [technical evaluation](../staff-planning-backend/technical-evaluation/) generates alternative staff assignments, labels changes with a reference policy, balances the cases, runs three LLM assessment workflows and judges their outputs. Use its own working directory. Its input files, caches, logs and trace collector can contain sensitive staff and client information.

## Set up

Start at the checkout root with uv installed.

```sh
cd staff-planning-backend/technical-evaluation
uv sync --locked
```

All data paths are already populated here. The local replay needs no API credentials or trace collector. On Windows set `$env:PYTHONUTF8 = "1"` in PowerShell for Unicode output. Copy [.env.example](../staff-planning-backend/technical-evaluation/.env.example) to `.env` in this directory only when changing the configuration.

| Variable | Value to supply |
|---|---|
| `STAFF_TECH_CACHE_ONLY` | Defaults to `1`. Read the bundled case responses with tracing disabled. Set `0` only when generating new model output. |
| `STAFF_HIGH_PRIORITY_CATEGORY`, `STAFF_MEDIUM_PRIORITY_CATEGORY` | Optional installation-specific overrides. The two values for `klient[].vertretungab.id` are the defaults in `feature_retrieval/client_features.py`. |
| `OPENAI_BASE_URL`, `OPENAI_API_KEY` | Base URL including `/v1` and a credential acceptable to the authorized OpenAI-compatible inference service. Set both for fresh model generation and judging. The loopback URL in the template is an example. |
| `MODEL_NAME` | Requested model alias. The technical assessment and judge case records identify `Qwen3.6-27B`. The generation CLI can override it with `--model`. Judge CLIs use `--judge-model` for the judge and `--model` for the evaluated model directory. |
| `PHOENIX_COLLECTOR_ENDPOINT` | Base URL of an authorized private Phoenix OTLP/HTTP collector, including the trailing slash. The code appends `v1/traces`. To start a local collector on port 6006, run `uv run --locked python -m phoenix.server.main serve` in a second terminal in `technical-evaluation/`. Prompts and outputs are traced. |

## Generate optimizer cases

The optimizer reads the rosters, schedules, travel distances, availability dates, experience counts and display-name mappings in `data/`. Keep the IDs consistent across the following files. Experience lists store one element per recorded interaction because the solver uses their length.

| File | Fields read in this workflow |
|---|---|
| `ma.json` | Staff objects with `id`, care and diabetes qualifications (`kannpflege`, `kanndiabetes`) and nullable `zeitlicheeinschraenkung-uhrzeit` in HH:MM:SS. |
| `klient.json` | Client `id`, `schule.id`, `vertretungab.id`, qualification flags (`hatdiabetes`, `brauchtpflege`), and `aktuellerstundenplan` with German weekday-prefixed `von`/`bis` times. |
| `vertretungsfall_all.json` | Dated substitution records with `startdatum`, `enddatum` (YYYY-MM-DD), `typ`, and linked `mavertretend.id` and/or `klientzubegleiten.id` on the corresponding `mabw` rows. |
| `dist_ma_sch.json` | Linked `mitarbeiterin.id`, `schule.id` and `einfachdistanzluft` in metres. |
| `experience_log.json` | Per-staff `ma` and `client_experience` / `school_experience` maps whose list lengths give the recorded experience counts. |
| `name_mappings.json`, `school_name_mappings.json` | ID-to-pseudonym objects for consistent displayed labels. The program can create pseudonyms for previously unseen IDs in this directory. |

To generate a **new** case pool, use a fresh working directory. These PowerShell commands create one, copy only the bundled source inputs and run the component's scripts against empty cache paths. They keep the bundled cases available for replay.

```powershell
$component = (Get-Location).Path
$runDir = New-Item -ItemType Directory -Path ("fresh-run-" + [guid]::NewGuid().ToString("N"))
Copy-Item -Recurse ./data $runDir.FullName
Set-Location $runDir.FullName
uv run --locked --project $component python ../run_bfs_experiment.py
uv run --locked --project $component python ../calculate_complexity.py
uv run --locked --project $component python ../calculate_silver_labels.py
uv run --locked --project $component python ../balance_dataset.py
```

For a quick optimizer run, append `--date 2025-03-17 --target-count 2` to the BFS command. Run complexity and policy labeling on the result. Balancing needs a pool containing each policy class. Return to `$component` to use the complete supplied pool. On macOS/Linux use a new subdirectory, copy `data/` into it, then run the same scripts with `uv run --locked --project .. python ../SCRIPT.py`.

The native breadth-first search (BFS) starts with an unconstrained solution and explores up to three forced alternatives per node using CPMpy and OR-Tools. Its defaults visit March 17–21 and 25–29, 2025, with a cap of 201 nodes per date. The number of feasible alternatives depends on the date and source records. The optimizer weights are defined in `optimize/SoftConstraintHandler.py`.

Under `cache_experiments/`, BFS writes recommendation JSON to `cache_recommendations/<date>/`, full changes to `cache_diffs/<date>/<parent>_to_<child>.json` and paired added/removed assignments to `cache_simple_diffs/` at the same relative key. Complexity and policy labeling write `cache_complexity/` and `cache_silver_labels/`. Balancing selects equal counts of the three policy labels, stratified by date, complexity quartile and triggered rules. It needs at least one case of each label and writes `cache_balanced_sample.json` with its selected `diff_keys`. A two-node smoke run can supply inputs for complexity and labeling. Use a full case pool for balancing.

## Generate assessments and run judges

The bundled `cache_experiments/` contains both diff formats, the policy labels and complexity records for 1,800 parent/child changes, plus the balanced 150-key manifest. The selected records include 450 assessments from `cache_evaluations/` (full, simple and simple_direct), 450 clarity/coherence validations and per-case trigger-fact and divergence judgments for applicable cases. Full diffs carry `stats`, `vorher`, `nachher` and `new_mas`. Simplified diffs carry the removed and added prepared assignments. See [generation](../staff-planning-backend/technical-evaluation/evaluate_experiment_diffs.py) and [judgment pairs](../staff-planning-backend/technical-evaluation/experiment_validation_pairs.py) for the precise field projections.

From `technical-evaluation/` run these commands to process the saved cases with the real experiment entry points. With `STAFF_TECH_CACHE_ONLY=1` they reuse the matching case-level responses and rebuild their summaries locally. A missing case response requires a configured model to regenerate.

```sh
uv run --locked python evaluate_experiment_diffs.py --model Qwen3.6-27B
uv run --locked python validate_experiment_outputs.py --model Qwen3.6-27B --judge-model Qwen3.6-27B
uv run --locked python analyze_trigger_fact_preservation.py --model Qwen3.6-27B --judge-model Qwen3.6-27B
uv run --locked python analyze_divergence.py --model Qwen3.6-27B --judge-model Qwen3.6-27B
```

To generate **new** assessments and judgments on a newly computed balanced pool, stay in its fresh directory. Copy the component’s `.env.example` to `.env` there. Set `STAFF_TECH_CACHE_ONLY=0`, the model endpoint, API key and collector as described above. Run the same four commands from that directory using `uv run --locked --project .. python ../SCRIPT.py` followed by the model flags shown above. The fresh folder starts with no saved assessments, validations or internal LLM response cache.

For a fresh model run on the **supplied case selection**, open a new PowerShell terminal at the checkout root. Run these commands to copy the selected inputs into a new working directory.

```powershell
Set-Location staff-planning-backend/technical-evaluation
$runDir = New-Item -ItemType Directory -Path ("fresh-model-" + [guid]::NewGuid().ToString("N"))
$inputs = New-Item -ItemType Directory -Path (Join-Path $runDir.FullName 'cache_experiments')
foreach ($entry in 'cache_balanced_sample.json','cache_diffs','cache_simple_diffs','cache_silver_labels','cache_complexity') {
    Copy-Item -Recurse (Join-Path 'cache_experiments' $entry) $inputs.FullName
}
Copy-Item .env.example (Join-Path $runDir.FullName '.env')
Set-Location $runDir.FullName
```

Configure the new directory’s `.env` for live generation before launching the model stages. The optimizer generates new plans in this directory and the model writes new assessments.


| Stage | Input and output |
|---|---|
| Full evidence (`full`) | Summarizes the full statistics and the before/after assignment tables in parallel, then assesses the two summaries. |
| Condensed evidence (`simple`) | Passes the removed/added assignments to both summary steps, then assesses the summaries. |
| Direct summary (`simple_direct`) | Sends the removed/added assignments to a single assessment call. |
| Assessment records | Writes `cache_experiments/cache_evaluations/<mode>__Qwen3_6-27B/<key>` with `model`, `evaluation_mode`, `assessment.score`, explanation fields, and token information when the service supplies usage. The command can continue after individual case errors. Inspect its evaluated count and three per-mode counts. |
| Clarity/coherence | Judges each summary, assessment or direct assessment against its step input. Writes `cache_experiments/cache_validations/<mode>/<key>` with per-step scores (0–10) and explanations. |
| Trigger facts | Evaluates the planner-facing assessment text for the applicable silver-label facts and records mention, polarity, explicitness and contradiction under `cache_experiments/analysis/trigger_fact_preservation/`. |
| Divergence | Examines cases where the full assessment and the rule policy disagree. Writes divergence categories and explanations under `cache_experiments/analysis/divergence_analysis/`. |

Re-runs can use stored outputs. The CLIs also accept `--overwrite-cache`; use a new workspace when changing models or prompts, as some inner caches are shared across runs. Generation and judgment use the prompts in `llm/prompts/`, Pydantic types in `llm/response_models/`, and Instructor tool calls through the configured Chat Completions service.

## Model configuration

| Role | Request settings |
|---|---|
| Assignment summary, statistics summary, assessment and direct assessment | Temperature 0.7, top-p 0.8, presence penalty 1.5, top-k 20. |
| Clarity, coherence and divergence judges | Temperature 0.3, top-p 0.8, presence penalty 1.0, top-k 20. |
| Trigger-fact judge | Temperature 0.2, top-p 0.8, presence penalty 0.5, top-k 20. |

The generation and judge clients set `chat_template_kwargs.enable_thinking=false`. For a live run, serve `cyankiwi/Qwen3.6-27B-AWQ-BF16-INT4` with vLLM under the alias `Qwen3.6-27B`. The endpoint must support tool calls, `top_k` and the thinking-mode setting.

## Calculate warning preservation

From `technical-evaluation/`, run the following command on the selected cases after assessment generation.

```sh
uv run --locked python analyze_warning_preservation.py --model Qwen3.6-27B
```

The command compares each workflow's assessment to the policy label. Warning preservation counts both warning labels as a warning. The hard-case row restricts the denominator to cases labeled `ablehnen` by the policy. The output directory `cache_experiments/analysis/warning_preservation/` contains a CSV and a JSON summary.
