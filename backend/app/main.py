from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect,select
from alembic import command
from alembic.config import Config
from app.database.session import engine,SessionLocal
from app.api.routes import router
from app.services.evaluation import ensure_models,evaluate
from app.services.challenges import create_challenge
from app.models.entities import GeneratedImage
from fastapi.staticfiles import StaticFiles

@asynccontextmanager
async def lifespan(app):
    fresh=not inspect(engine).has_table("generated_images")
    cfg=Config(str(Path(__file__).resolve().parents[1]/"alembic.ini"))
    command.upgrade(cfg,"head")
    with SessionLocal() as db:
        ensure_models(db)
        if fresh:
            cs=[create_challenge(db,7000+i,("easy","medium","hard","expert")[i%4]) for i in range(8)]
            evaluate(db,cs,"mock")
    try:
        yield
    finally:
        engine.dispose()

app=FastAPI(title="GRIDSIGHT AI",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_methods=["GET","POST","PATCH","DELETE"],allow_headers=["Content-Type"])
app.include_router(router)
frontend_dist=Path(__file__).resolve().parents[2]/"frontend"/"dist"
if frontend_dist.is_dir():
    app.mount("/",StaticFiles(directory=frontend_dist,html=True),name="frontend")

