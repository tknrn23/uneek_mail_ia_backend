from pydantic import BaseModel
from typing import Dict, Any, List

class IndexRequest(BaseModel):
    text: str
    metadata: Dict[str, Any] = {}

class SearchRequest(BaseModel):
    query: str
    limit: int = 5

class SearchResult(BaseModel):
    content: str
    metadata: Dict[str, Any]
