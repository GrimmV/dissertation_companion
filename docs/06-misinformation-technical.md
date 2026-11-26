# Run the misinformation technical evaluation

The experiment builds an evidence trace for a random forest prediction, asks a model to assess whether the prediction is reliable, and scores the result. The main input contains 240 statements with semantic features. The full experiment evaluates 17 fixed cases from each of six truth-label groups, with five repetitions. The groups are `pof` (pants on fire), `false`, `mostly_false`, `half_true`, `mostly_true` and `true`.

## Set up

From the repository root, open two terminals. In the first terminal start the local Phoenix server. Phoenix stores experiment inputs, traces, annotations and outputs.

```sh
cd misinformation-backend/technical
uv sync --locked
uv run --locked python -m phoenix.server.main serve
```

In the second terminal prepare the configuration.

```sh
cd misinformation-backend/technical
uv run --locked python -c "from pathlib import Path; p = Path('.env'); p.exists() or p.write_bytes(Path('.env.example').read_bytes())"
```

The [.env template](../misinformation-backend/technical/.env.example) uses Phoenix at `http://127.0.0.1:6006`. Set `PHOENIX_WORKING_DIR` in the first terminal before starting Phoenix if you want a separate database for this experiment. On Windows, set `$env:PYTHONUTF8 = "1"` in both PowerShell terminals for Unicode console output.

Run Ollama with `qwen3:30b-a3b-instruct-2507-q4_K_M` available under that name. Configure the serving model with `PARAMETER num_ctx 65536`. Its OpenAI-compatible chat API must accept structured tool calls. If you serve the model under a local alias, enter that alias in the two model fields.

| Role | Settings in `.env` |
|---|---|
| Assessment generator | `MODEL_NAME=qwen3:30b-a3b-instruct-2507-q4_K_M`, `OLLAMA_ENDPOINT=http://127.0.0.1:11434/v1`. `NO_THINKING=True` adds `/no_think` to the generator's system message. |
| Quality judge | `MODEL_NAME_2=qwen3:30b-a3b-instruct-2507-q4_K_M`, `OLLAMA_ENDPOINT_2=http://127.0.0.1:11434/v1`. The judge uses the non-thinking checkpoint and typed response schemas. |
| Divergence diagnosis | The final diagnosis command uses `DIVERGENCE_MODEL=gpt-5-mini-2025-08-07`, `OPENAI_BASE_URL=https://api.openai.com/v1` and your `API_KEY`. It sends a selected assessment trace to this service. |
| Storage | `PHOENIX_REST_URL` and `PHOENIX_COLLECTOR_ENDPOINT` point to your Phoenix HTTP server. `OUTPUT_DIR=outputs` selects the directory for JSON exports. |

## Generate and evaluate

In the second terminal, run one case through the experiment and export its result.

```sh
uv run --locked python structured_experiment.py --stratum pof --max-cases 1 --repetitions 1
uv run --locked python phoenix_data_retriever.py --max-cases 1
```

The seven evidence records cover the post's SHAP values, two feature distributions, performance metrics, the confusion matrix, global feature importance and partial dependence. The generator writes technical and plain-language summaries and an overall trust judgment. Phoenix runs six model-based quality checks and a deterministic label-alignment score. Open `http://127.0.0.1:6006` to inspect each case and score.

The example writes `outputs/experiments_first_1/pof/exp-1.json` when the Phoenix database starts empty. For the complete evaluation run the same two entry points without the limits.

```sh
uv run --locked python structured_experiment.py
uv run --locked python phoenix_data_retriever.py
```

The full exports are under `outputs/experiments/<stratum>/exp-<number>.json`. Repetitions are numbered chronologically within each dataset. Each generation command issues new model calls. Export reads completed runs from Phoenix.

For a diagnosis, provide one or more exported run files and configure the divergence model. Cases trigger a new model call if the assessor trusts a wrong RF prediction or distrusts a correct one. The resulting JSON includes the selection decision for every case.

```sh
uv run --locked python meta_analysis/experiment.py outputs/experiments_first_1/pof/exp-1.json --output outputs/diagnoses.json
```

## Use the classifier inputs

The default `FEATURE_REPRESENTATION=semantic` reads `data/semantic_predictions.csv`. To evaluate the linguistic classifier, use `FEATURE_REPRESENTATION=linguistic` and `OUTPUT_DIR=outputs/linguistic`. It reads `data_features/linguistic_predictions.csv`. Both directories include the matching five XAI files. The experiment reads these intermediates on each run.

| Input | Format |
|---|---|
| Prediction table | CSV with post `id`, `speaker`, `date`, `statement`, `avatar`, six-level `label`, grouped `new_label`, three-class `prediction`, `prob_class_0` through `prob_class_2` and the classifier's feature values. |
| `shap.csv`, `feature_importance.csv` | JSON containing per-post feature contributions and global per-class importances. |
| `pdp.csv` | JSON with partial-dependence grids and per-class values. |
| `metrics.csv`, `confusion.csv` | JSON containing the RF metrics and its three-class confusion matrix. |

To rebuild the inputs, run the [semantic](05-semantic-features.md) or [linguistic](04-linguistic-features.md) feature pipeline and its staging command. Set `FEATURE_REPRESENTATION` to the corresponding representation and `XAI_DATA_DIR` to the staged directory under this component. The experiment finds the prediction table in that directory. `RF_CSV` can override the table path. Set a separate `OUTPUT_DIR` for the new exports.
