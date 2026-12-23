# GRIDSIGHT AI

**Generate. Challenge. Evaluate. Understand.**

A local visual reasoning benchmark workspace. Generate synthetic evacuation schematics, derive verified questions from scene data, evaluate a vision provider, and export reports.

## Quick start

Requirements are Python 3.11 or newer and Node.js 22.12 or newer.

From the project root, create the Python environment and install dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item .env.example .env
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, from the project root

```powershell
cd frontend
npm install
npm run dev
```

Open [the workspace](http://127.0.0.1:5173) and [the API documentation](http://127.0.0.1:8000/docs). On macOS or Linux, use `.venv/bin/python` and `cp .env.example .env`.

The first backend start applies migrations and creates eight sample scenes and one **mock** evaluation. All statistics come from SQLite. Subsequent starts preserve the workspace.

## Live model evaluation

Set `OPENAI_API_KEY` and optionally `OPENAI_VISION_MODEL` in the root `.env`, then restart the backend. Select the configured provider on Model evaluation. Live requests send the generated image and question to OpenAI and may incur API charges. No reference answer is sent to the live provider. Mock responses use a deterministic simulator and must not be interpreted as AI performance.

## Demo walkthrough

1. Open Generate challenges and enter a seed and difficulty.
2. Generate a challenge and inspect its floor plan, questions, answers, and verification methods.
3. Use New questions to replace the task set while retaining the scene. Reproduce the initial scene from its seed when needed.
4. Open Model evaluation, select a challenge and the mock provider, then run the evaluation.
5. Inspect individual responses in Evaluation history. Use Analytics and Model comparison to filter recorded results.
6. Download CSV or PDF from Analytics.

Generate a benchmark dataset from the Generate challenges page. The included `datasets/sample` contains 20 scenes and 120 verified tasks across four difficulty levels. The included reports are mock demonstrations.

## Tests

From the project root

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q
cd ../frontend
npm test
npm run build
```

Backend tests cover scene determinism, graph algorithms, ambiguous tasks, scoring, API lifecycle, missing provider configuration, dataset creation, and report downloads. Frontend tests cover shared helpers.

## Rebuild the sample

From `backend`, run `../.venv/Scripts/python.exe -m app.demo`. This adds scenes and a mock run to the configured database and writes the portable sample and reports. For an isolated rebuild, point `GRIDSIGHT_DATABASE_URL` and `GRIDSIGHT_DATA_DIR` to a separate temporary database and image directory first.

## Project map

- `backend/app/generators` contains the scene renderer and question templates.
- `backend/app/algorithms` contains graph and spatial calculations.
- `backend/app/evaluators` contains provider adapters and scoring.
- `backend/app/services` contains persistence workflows, analytics, and exports.
- `backend/migrations` contains versioned database migrations.
- `frontend/src` contains the React workspace.
- `documentation` contains architecture and deployment notes.

See [deployment](documentation/deployment.md) and [architecture](documentation/architecture.md).

