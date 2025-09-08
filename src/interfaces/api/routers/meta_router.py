from fastapi import APIRouter
from pydantic import BaseModel
from src.infrastructure.db.schema_introspector import list_user_tables
from src.infrastructure.db.sqlite import get_connection

router = APIRouter(prefix="/db", tags=["db"])

class TableInfo(BaseModel):
    name: str
    columns: list[str]

@router.get("/tables", response_model=list[TableInfo])
def get_tables():
    names = list_user_tables()
    conn = get_connection()
    cur = conn.cursor()
    result: list[TableInfo] = []
    for t in names:
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = [r["name"] for r in cur.fetchall()]
        result.append(TableInfo(name=t, columns=cols))
    return result