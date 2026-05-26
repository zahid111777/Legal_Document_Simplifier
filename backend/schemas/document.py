from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any


class DocumentResponse(BaseModel):
    id: int
    original_filename: str
    file_type: str
    risk_score: Optional[int] = None
    upload_date: datetime
    is_analyzed: bool

    class Config:
        from_attributes = True


class DocumentDetail(BaseModel):
    id: int
    original_filename: str
    file_type: str
    extracted_text: str
    risk_score: Optional[int] = None
    upload_date: datetime
    is_analyzed: bool

    class Config:
        from_attributes = True


class AnalyzeRequest(BaseModel):
    pass
