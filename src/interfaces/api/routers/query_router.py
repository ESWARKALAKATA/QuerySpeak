from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from src.application.services.query_service import QueryService
from src.common.errors import NL2SQLError

router = APIRouter(prefix="/query", tags=["query"])
_service = QueryService()

class QueryRequest(BaseModel):
    question: str = Field(..., description="Natural language question")
    max_results: int | None = Field(default=None, description="Optional max rows to return")
    table_name: Optional[str] = Field(default=None, description="Optional table to scope the query (SalesData or WorkshopData)")

class QueryResponse(BaseModel):
    sql: str
    columns: list[str]
    rows: list[dict]

@router.post("", response_model=QueryResponse)
def post_query(body: QueryRequest):
    try:
        result = _service.query(question=body.question, max_results=body.max_results, table_name=body.table_name)
        return result
    except NL2SQLError as e:
        raise HTTPException(status_code=400, detail=str(e))
