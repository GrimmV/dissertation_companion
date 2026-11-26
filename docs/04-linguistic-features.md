# Extract linguistic features

The extractor reads the English text of each post and calculates all nine features locally. The English tokenizer and part-of-speech tagger are included in `nltk_data/`. After installing the Python dependencies, extraction runs without an internet connection or model service.

From the checkout root:

```sh
cd misinformation-feature-extraction
uv sync --locked --group linguistic
uv run --locked --group linguistic python tone_prep/feature_extraction.py
uv run --locked --group linguistic python model_training_features_rf.py
uv run --locked --group linguistic python -m utils.retrieve_xai_features
```

| Stage | What it reads and writes |
|---|---|
| Extract | Reads `tone_prep/statements.csv` and writes `generated/linguistic.csv` with the input columns and nine new fields. The fields count characters, alphanumeric words, uppercase words and five parts of speech (nouns, verbs, adjectives, pronouns and adverbs). The ninth field is average alphanumeric word length. |
| Train | Fits a 100-tree random forest with maximum depth 5 and seed 43. Writes the model to `model/linguistic_model_rf.pkl` and the predictions, grouped labels and three class probabilities to `data_features/linguistic_predictions.csv`. |
| Explain | Writes per-post SHAP contributions, class-level feature importances, partial dependence, classification metrics and a confusion matrix to `data_features/{shap,feature_importance,pdp,metrics,confusion}_features.csv`. The five files contain JSON. |

The included table contains 240 posts. To extract features from another UTF-8 CSV, pass `--input your_posts.csv --output generated/linguistic.csv` to `feature_extraction.py`. Extraction uses only the `statement` column. Training and XAI export also require a unique numeric `id` and integer `label`. The label pairs 0/1, 2/3 and 4/5 form the three RF classes. Include all three classes.

To use the new predictions and explanations in the [misinformation technical evaluation](06-misinformation-technical.md), copy the six files to a new directory with the command below. Set `FEATURE_REPRESENTATION=linguistic` and `XAI_DATA_DIR=generated/linguistic` in the technical component's `.env`. Leave `RF_CSV` unset to use the prediction table from the same directory.

```sh
uv run --locked --group linguistic python stage_technical_inputs.py linguistic --destination ../misinformation-backend/technical/generated/linguistic
```
