from pydantic import BaseModel
from datetime import datetime
from typing import Any


class AnalysisResultResponse(BaseModel):
    id: int
    document_id: int
    pass_type: str
    result_json: str
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisStatusResponse(BaseModel):
    document_id: int
    is_analyzed: bool
    risk_score: int | None = None
    results: list[AnalysisResultResponse] = []
