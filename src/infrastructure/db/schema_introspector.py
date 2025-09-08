from typing import List, Optional
from src.infrastructure.db.sqlite import get_connection

USER_TABLES = ("SalesData", "WorkshopData")

def list_user_tables() -> List[str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"
    )
    return [r["name"] for r in cur.fetchall() if r["name"] in USER_TABLES]

def build_schema_ddl(table_name: Optional[str] = None) -> str:
    """
    Return a compact DDL-like description of tables/columns in SQLite.
    If table_name is provided, only include that table. Otherwise, default to SalesData (if present),
    falling back to all user tables when SalesData is missing.
    """
    conn = get_connection()
    cur = conn.cursor()

    if table_name:
        tables = [table_name] if table_name in list_user_tables() else []
    else:
        available = list_user_tables()
        tables = [t for t in available if t == "SalesData"] or available

    lines: List[str] = []
    for t in tables:
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = cur.fetchall()
        col_defs = []
        for c in cols:
            col_name = c["name"]
            col_type = c["type"] or "TEXT"
            notnull = " NOT NULL" if c["notnull"] else ""
            pk = " PRIMARY KEY" if c["pk"] else ""
            col_defs.append(f"{col_name} {col_type}{notnull}{pk}")
        lines.append(f"CREATE TABLE {t} ({', '.join(col_defs)});")
    return "\n".join(lines)
