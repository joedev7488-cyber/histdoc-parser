import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from pydantic import BaseModel
from typing import Optional, List
from .database import Base


# --- SQLAlchemy ORM ---

class DocumentRecord(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    raw_text = Column(Text, nullable=True)
    extracted_json = Column(Text, nullable=True)  # JSON string
    image_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    @property
    def extracted(self):
        if self.extracted_json:
            return json.loads(self.extracted_json)
        return None


# --- Pydantic schemas ---

class UploadResponse(BaseModel):
    doc_id: int
    filename: str
    raw_text: str

    class Config:
        from_attributes = True


class ExtractedFields(BaseModel):
    persons: List[str] = []
    dates: List[str] = []
    places: List[str] = []
    acreage: List[str] = []
    boundaries: List[str] = []
    deed_numbers: List[str] = []


class ParseRequest(BaseModel):
    doc_id: Optional[int] = None
    raw_text: Optional[str] = None


class ParseResponse(BaseModel):
    doc_id: Optional[int] = None
    raw_text: str
    extracted: ExtractedFields


class DocumentSummary(BaseModel):
    id: int
    filename: str
    created_at: datetime
    persons: List[str] = []
    dates: List[str] = []
    places: List[str] = []
    acreage: List[str] = []
    boundaries: List[str] = []
    deed_numbers: List[str] = []
    has_raw_text: bool = False

    class Config:
        from_attributes = True
