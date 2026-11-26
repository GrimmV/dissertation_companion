# Run the qualitative misinformation interview

The Advisor at `/` guides a participant through two posts. Each case shows the classifier flag, semantic features, a saved trust assessment, rationale and visualizations. Follow the [installation instructions](../README.md) for uv, Node and npm. Stop the quantitative study first if it is using the same ports.

## Start the interview

Open two terminals at the repository root. The following commands use PowerShell. On macOS and Linux use `cp -n .env.example .env` for the configuration step and `npm` in place of `npm.cmd`.

**Terminal 1 — Flask on port 8080**

```powershell
cd misinformation-backend/study
if (!(Test-Path .env)) { Copy-Item .env.example .env }
uv sync --locked
uv run --locked python app2.py --mode qualitative
```

**Terminal 2 — SvelteKit on port 5173**

```powershell
cd misinformation-frontend/qualitative-follow-up
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd ci --legacy-peer-deps --no-fund --no-audit
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

1. Open **http://127.0.0.1:5173/**. Sign in with `local-study-user`. The Advisor opens case 1 (post 34) on the same page.
2. Read the assessment. Open **Analysis Rationale** and the visualizations to inspect the evidence. Choose a judgment, enter a note and select **Confirm**. The Advisor opens case 2 (post 26).
3. Complete the second judgment to reach **Interview complete**. **Start a new session** returns to sign-in and clears the interview progress. It is available during the interview and on completion. 

## Configuration and inputs

The [study backend](../misinformation-backend/study) reads `data/semantic_predictions.csv` for the post, RF flag and features. Its four `observations/experiments_raw_v1.4/{false,mostly_true,pof,true}/exp-4.json` arrays supply the saved rationale, trust rating and visualization modules. Opening either interview case reads these local files. Post headers display the author’s initials locally.

The backend and frontend each read a local `.env`. By default Flask uses `PORT=8080`. The frontend uses `PUBLIC_BASE_URL=http://127.0.0.1`, `PUBLIC_PORT=:8080`, and `PUBLIC_API_ENDPOINT_POSTS`, `PUBLIC_API_ENDPOINT_EVALS` and `PUBLIC_API_ENDPOINT_CHAT` for the three routes. Use the same `STUDY_USERNAMES` list on both sides. Only conversational questions use the backend’s `CHAT_MODEL` (default `gpt-4.1-mini`), `OPENAI_BASE_URL` and `API_KEY`. To collect new events, set the frontend’s `PUBLIC_FIREBASE_DATABASE_URL` to your Firebase Realtime Database study node. Leaving this empty skips event uploads. Restart the appropriate service after changing settings.

## Generate post predictions and assessments

To use a new RF post table, follow [semantic extraction and forest training](05-semantic-features.md) and set backend `STUDY_POSTS_CSV` to the resulting `data_tone/semantic_predictions.csv`. Keep the case IDs in the new file.

To generate fresh assessments, configure the model and tracing service in the [technical evaluation](06-misinformation-technical.md). From `misinformation-backend/study/` run:

```sh
uv run --locked --project ../technical python generate_explanations.py --mode qualitative --output generated/qualitative
```

The generator uses RF and XAI evidence for the 34 posts available in this service mode and writes one `<stratum>/exp-4.json` array per stratum. To use a newly trained model, add `--input-dir PATH` pointing to the staged `semantic_predictions.csv` and five corresponding XAI files. Choose a new output directory. Set `QUALITATIVE_EXPLANATIONS_DIR=generated/qualitative` in the study backend's `.env` and restart Flask. To assemble a cache from existing experiment records, add `--from-exports PATH` and supply a directory containing the four `<stratum>/exp-4.json` arrays.
