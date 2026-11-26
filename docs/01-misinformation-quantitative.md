# Run the quantitative misinformation study

Participants complete two quizzes, select posts, assess them with the Dashboard and Advisor, and answer a questionnaire after each block. The frontend and backend read the bundled post predictions and assessments. Follow the [installation instructions](../README.md) for uv, Node and npm.

![Prepared cases and assessments reach the Dashboard and Advisor through the study API. Recorded session events feed the behaviour and survey analysis.](figures/quantitative-misinformation-architecture.png)

## Start the study

Start two terminals at the repository root. These commands use PowerShell. On macOS and Linux use `cp -n .env.example .env` for the configuration step and `npm` in place of `npm.cmd`.

**Terminal 1 — Flask on port 8080**

```powershell
cd misinformation-backend/study
if (!(Test-Path .env)) { Copy-Item .env.example .env }
uv sync --locked
uv run --locked python app2.py --mode quantitative
```

**Terminal 2 — SvelteKit on port 5173**

```powershell
cd misinformation-frontend/quantitative-study
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci --legacy-peer-deps --no-fund --no-audit
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

1. Open `http://127.0.0.1:5173/` and sign in with `local-study-user`. Each sign-in starts a new session. Reloading a study page in the same tab restores its saved step.
2. Read the instructions and complete the two quizzes. Select at least six posts whose displayed flag you dispute, then select **Start Assessment**.
3. Inspect the Dashboard, submit and confirm each judgment with a note, and complete the first questionnaire after three posts. Repeat with the Advisor and the second questionnaire.

## Data and services

The [service](../misinformation-backend/study) reads `data/semantic_predictions.csv` and the four `observations/experiments_raw_v1.4/{false,mostly_true,pof,true}/exp-1.json` arrays. Post IDs join the classifier’s flag and class probabilities to the saved trust rating, reasons and module visualizations. Post headers display the author’s initials locally.

The backend and frontend each read a local `.env`. The templates set backend `PORT=8080`, frontend `PUBLIC_BASE_URL=http://127.0.0.1`, `PUBLIC_PORT=:8080`, and the `PUBLIC_API_ENDPOINT_POSTS`, `PUBLIC_API_ENDPOINT_EVALS` and `PUBLIC_API_ENDPOINT_CHAT` routes. Both sides use `STUDY_USERNAMES`. Use the same comma-separated list in both files when configuring participant logins.

Opening posts and explanations uses the local Flask service. Only the optional chat calls `CHAT_MODEL` (default `gpt-4.1-mini`) at `OPENAI_BASE_URL` with the backend’s `API_KEY`. For event collection, set frontend `PUBLIC_FIREBASE_DATABASE_URL` to the study node in your Firebase Realtime Database. An empty value skips uploads. A newly collected Firebase export uses the `eval-1` node. Restart the services after editing configuration.

## Generate post predictions and assessments

[Semantic extraction and forest training](05-semantic-features.md) produces `data_tone/semantic_predictions.csv`. To serve it, set `STUDY_POSTS_CSV` in the backend’s `.env` to the resulting file. It must contain the study post IDs.

Configure the generator and tracing service in the [technical workflow](06-misinformation-technical.md). Run the following from `misinformation-backend/study/` to generate new assessments from the main semantic model for all 35 cases.

```sh
uv run --locked --project ../technical python generate_explanations.py --mode quantitative --output generated/quantitative
```

To use a newly trained classifier, pass `--input-dir PATH` pointing to the staged `semantic_predictions.csv` and its five matching XAI files. Use a new output directory, set `QUANTITATIVE_EXPLANATIONS_DIR=generated/quantitative` in the study service’s `.env`, and restart Flask to serve the new results. To assemble a cache from previously generated experiment records, add `--from-exports PATH` and supply a source directory with one `<stratum>/exp-1.json` array per stratum.

## Analyze the quantitative study

The [behaviour notebook](../misinformation-study-analysis/behaviour_analysis.ipynb) reads [behaviour-events.json](../misinformation-study-analysis/data/behaviour-events.json). It keeps the condition introductions, all judgment submissions (including repeated submissions), and the interaction markers counted by the analysis. Post IDs identify repeated submissions. Decision labels are included for the cohort used to calculate agreement and reliance. The Advisor reference comes from `data/semantic_predictions.csv` and `data/experiments_raw_v1.4/{false,mostly_true,pof,true}/exp-4.json`.

The behaviour file preserves event order and the measured intervals within each condition. Its clock starts at midnight for Dashboard and noon for Advisor on the cohort date. Interaction count markers take the time of the preceding introduction or judgment. Use these markers for counts. The displayed event totals count the retained analysis events, and the displayed clock times are relative to the condition anchors.

The [survey notebook](../misinformation-study-analysis/survey_analysis.ipynb) reads [survey-responses.json](../misinformation-study-analysis/data/survey-responses.json). Each participant has two questionnaires, numbered 1 for Dashboard and 2 for Advisor in the `datetime` field. The original item scores are retained for cognitive load, suitability and trust. The two files use independent participant labels. Pair responses within each file.

To analyze a separate collection, change the input path in the first file-reading cell of each notebook to your Firebase export. Both readers accept the original `eval-1` structure. The supplied notebooks implement the recorded two-condition study design and check its expected sample size and cohorts.

From the repository root, execute both notebooks with the bundled data.

```sh
cd misinformation-study-analysis
uv sync --locked
uv run --locked python run_analysis.py behaviour
uv run --locked python run_analysis.py survey
```

Behaviour writes `decision-times-values.csv`, `decision-times-summary.json` and the decision-time figures. Survey writes the questionnaire figures and saves its calculated scale and item summaries in the executed notebook. For interactive use, run `uv run --locked jupyter notebook` in this directory and open [behaviour_analysis.ipynb](../misinformation-study-analysis/behaviour_analysis.ipynb) or [survey_analysis.ipynb](../misinformation-study-analysis/survey_analysis.ipynb).


To regenerate the Advisor reference for a new behaviour analysis, configure the technical model service and run the following command from the analysis directory. Set the first behaviour cell's `explanation_cache` to `generated/analysis` in your working copy. This selects the newly generated assessments when computing agreement with the recorded judgments.

```sh
uv run --locked --project ../misinformation-backend/technical python ../misinformation-backend/study/generate_explanations.py --mode analysis --output generated/analysis
```
