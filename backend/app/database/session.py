from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine=create_engine(settings.gridsight_database_url,connect_args={"check_same_thread":False} if settings.gridsight_database_url.startswith("sqlite") else {})
if settings.gridsight_database_url.startswith("sqlite"):
    @event.listens_for(engine,"connect")
    def enable_foreign_keys(dbapi_connection, _):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")
SessionLocal=sessionmaker(bind=engine,expire_on_commit=False)

def get_db():
    with SessionLocal() as db: yield db

