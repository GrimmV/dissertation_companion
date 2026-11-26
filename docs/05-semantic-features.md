# Extract semantic features

The semantic extractor sends each post to `gpt-5-mini` and writes ten numeric scores to **`tone_prep/semantic_features.csv`**. This file is also included, so you can fit the forest and calculate explanations without repeating the model calls.

From the checkout root:

```sh
cd misinformation-feature-extraction
uv sync --locked --group semantic
```

## Prepare the statements

Both feature pipelines read `tone_prep/statements.csv`. To rebuild it from the three included input CSVs, run:

```sh
uv run --locked --group semantic python tone_prep/prepare_statements.py
```

The script pools `input_batch_1.csv` and `input_batch_2.csv` from `tone_prep/`, balances the six truth labels, and draws the same number per label from `input_pool.csv`. It assigns numeric post IDs, then draws 40 posts per label with seed 42. The resulting table has 240 rows, one per post.

## Calculate scores

To make new model requests, copy [.env.example](../misinformation-feature-extraction/.env.example) to `.env` in the feature component. In PowerShell, run `Copy-Item .env.example .env`. In a POSIX shell, run `cp .env.example .env`. Enter your credential in `API_KEY` and use `OPENAI_BASE_URL=https://api.openai.com/v1` or an authorized OpenAI-compatible endpoint serving the same model.

```sh
uv run --locked --group semantic python tone_prep/tone_analysis.py
```

For each row the request includes `statement`, `date`, `speaker` and `speaker_description`. The extractor uses Instructor's JSON mode and a three-attempt validation setting. It preserves the input columns and adds `us_vs_them_lang`, `exaggerated_certainty`, `source_quality`, `victim_villain_language`, `black_and_white_language`, `dehumanization`, `emotionality`, `reading_difficulty`, `sentiment` and `polarization`. Running the extractor writes the new scores to `tone_prep/semantic_features.csv`. Use `--output` to keep a separate copy.

## Fit the random forest and calculate explanations

These commands use the numeric scores in `tone_prep/semantic_features.csv`. You can start here with the included scores after installing the dependencies.

```sh
uv run --locked --group semantic python model_training_tone_rf.py
uv run --locked --group semantic python -m utils.retrieve_xai_tone
```

Training requires a unique numeric `id`, the integer `label` and the ten feature columns. The label pairs 0/1, 2/3 and 4/5 form the three classes. The forest fits 100 trees with maximum depth 12 and seed 43. It writes `model/tone_model_rf.pkl` and `data_tone/semantic_predictions.csv`. Each prediction row includes the post metadata, its ten scores, the grouped label, the RF prediction and three class probabilities.

The XAI exporter writes per-post SHAP contributions, class-level feature importances, partial dependence, metrics and the confusion matrix to `data_tone/{shap,feature_importance,pdp,metrics,confusion}.csv`. The five files contain JSON.

## Use the generated files

To use the new RF predictions and explanations in the [technical evaluation](06-misinformation-technical.md), stage the six files in a new directory:

```sh
uv run --locked --group semantic python stage_technical_inputs.py semantic --destination ../misinformation-backend/technical/generated/semantic
```

Set `FEATURE_REPRESENTATION=semantic` and `XAI_DATA_DIR=generated/semantic` in the technical component's `.env`. Leave `RF_CSV` unset. The study guides describe how to use regenerated predictions and assessments in the [quantitative study](01-misinformation-quantitative.md) and [qualitative follow-up](02-misinformation-qualitative.md).
