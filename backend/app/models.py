from pydantic import BaseModel
from enum import Enum
from typing import List


class ResearchMode(str, Enum):
    COMPANY = "company"
    MARKET = "market"


class ResearchResult(BaseModel):
    id: str
    query: str
    mode: str
    report: str
    sources: List[str]
    created_at: str


class HealthResponse(BaseModel):
    status: str
    version: str
