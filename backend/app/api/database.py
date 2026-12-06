from fastapi import APIRouter
from sqlalchemy import inspect, text

from app.core.database import engine

router = APIRouter(
    prefix="/api/database",
    tags=["Database"]
)


@router.get("/status")
def database_status():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    tables = inspect(engine).get_table_names()

    return {
        "status": "connected",
        "database": "SQLite",
        "total_tables": len(tables),
        "tables": tables
    }