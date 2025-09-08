import re
import sqlite3
from typing import Dict, List, Any, Tuple
import logging

from src.common.settings import settings
from src.common.errors import LLMResponseError, SQLValidationError
from src.infrastructure.db.sqlite import get_connection
from src.infrastructure.db.schema_introspector import build_schema_ddl
from src.infrastructure.llm.openai_client import LLMClient

logger = logging.getLogger(__name__)

ALLOWED_FIRST_TOKEN = re.compile(r"^\s*(WITH\s+[\s\S]+?\)\s*)?SELECT\b", re.IGNORECASE)
FORBIDDEN = re.compile(r"\b(INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX|ANALYZE)\b", re.IGNORECASE)

def _validate_sql(sql: str) -> str:
    # Only single statement (allow a single trailing semicolon)
    if ";" in sql.strip()[:-1]:
        raise SQLValidationError("Only a single statement is allowed.")
    if not ALLOWED_FIRST_TOKEN.search(sql):
        raise SQLValidationError("Only SELECT queries are allowed.")
    if FORBIDDEN.search(sql):
        raise SQLValidationError("Forbidden SQL keyword detected.")
    return sql.strip()

def _ensure_limit(sql: str, max_rows: int) -> str:
    if max_rows == 0:
        return sql
    if re.search(r"\bLIMIT\b\s+\d+", sql, flags=re.IGNORECASE):
        return sql
    if sql.endswith(";"):
        sql = sql[:-1]
    return f"{sql} LIMIT {max_rows};"

class QueryService:
    def __init__(self, llm: LLMClient | None = None):
        self.llm = llm or LLMClient()

    def query(self, question: str, max_results: int | None = None, table_name: str | None = None) -> Dict[str, Any]:
        max_rows = max_results or settings.max_results_default
        max_rows = min(max_rows, settings.max_results_hard_limit)

        schema = build_schema_ddl(table_name=table_name)
        sql_raw = self.llm.generate_sql(question=question, schema_ddl=schema, default_limit=max_rows).strip()
        if not sql_raw:
            raise LLMResponseError("Empty LLM response.")
        logger.debug(f"SQL from LLM before validation: {sql_raw!r}")

        try:
            sql_valid = _validate_sql(sql_raw)
        except SQLValidationError as e:
            # Surface the offending SQL for easier debugging
            logger.debug(f"Validation failed for SQL: {sql_raw!r}")
            raise SQLValidationError(f"{e} Offending SQL: {sql_raw!r}")

        sql = _ensure_limit(sql_valid, max_rows)
        logger.debug(f"Generated SQL (after limit): {sql!r}")

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(sql)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description] if cur.description else []
        except sqlite3.Error as e:
            raise SQLValidationError(f"SQLite error: {e}")

        data: List[Dict[str, Any]] = [dict(zip(cols, row)) for row in rows]
        return {"sql": sql, "columns": cols, "rows": data}
