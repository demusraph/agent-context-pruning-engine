from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class ContextFrame(BaseModel):
    frame_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    session_id: str
    content: str
    embedding: List[float]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict = Field(default_factory=dict)

class PruningResult(BaseModel):
    frame_id: uuid.UUID
    action: str  # "keep", "summarize", "purge"
    entropy_score: float
    similarity_score: float
    token_savings: int