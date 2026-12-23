# Deployment

## Render free deployment

The included `render.yaml` builds the Docker web service on Render's free plan.
Connect the repository as a Blueprint in Render and review the deployment plan.
The service uses temporary SQLite and image storage. A restart or redeploy can
erase generated challenges and evaluation history. Free instances can also spin
down when idle. The mock provider works without credentials.

## Local production build

Install the backend and frontend dependencies as described in the README. Build the frontend.

```powershell
cd frontend
npm run build
cd ../backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [the application](http://127.0.0.1:8000). FastAPI serves the built frontend when `frontend/dist` exists. The same process serves the API and interactive documentation.

## Configuration

Copy `.env.example` to `.env` in the project root. `GRIDSIGHT_DATABASE_URL` defaults to a SQLite file relative to the backend working directory. `GRIDSIGHT_DATA_DIR` defaults to `generated` in that directory. Use persistent paths for both when moving the installation. Configure the optional OpenAI key through the environment or the local .env file.

## Database migrations

Startup runs Alembic to the latest revision. To run migrations explicitly from `backend`

```powershell
..\.venv\Scripts\python.exe -m alembic upgrade head
```

Back up the database and generated image directory together. Evaluation history and reports are stored in SQLite.

## Operating scope

This distribution targets a single local workspace. Synchronous evaluations can take time and live requests can incur provider charges. Larger shared deployments need a job queue, a managed database, and a deployment design appropriate to their users and workload.

