from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# Har data source (PDF, Text, Web) parse hone ke baad isi format mein aayega
class UnifiedDocument(BaseModel):
  content: str
  metadata: Dict[str, Any] = Field(default_factory=dict)


# Ingestion (file/URL upload) response ke liye
class IngestResponse(BaseModel):
  status: str
  source: str
  chunks_indexed: int


# User ke chat sawaal ke liye
class ChatRequest(BaseModel):
  query: str
  session_id: Optional[str] = "default_user"
  filters: Optional[Dict[str, Any]] = None


# Har source citation dikhane ke liye
class SourceCitation(BaseModel):
  source: str
  snippet: str
  score: Optional[float] = None


# Final chat answer return karne ke liye
class ChatResponse(BaseModel):
  answer: str
  citations: List[SourceCitation] = Field(default_factory=list)
  route_used: str

