import os
import shutil
import tempfile
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent.router import run_rag_agent
from app.connectors.file_loader import UniversalFileConnector
from app.connectors.web_loader import WebPageConnector
from app.core.schema import ChatRequest, ChatResponse, IngestResponse
from app.pipeline.chunker import chunk_documents
from app.pipeline.indexer import HybridIndexer

app = FastAPI(
    title="Universal Agentic RAG API",
    description="Kisi bhi tarah ke data (PDF, Text, Web, Live APIs) par chalne wala RAG system",
    version="1.0.0",
)

# Frontend (React/Next.js/Chainlit) ko connect karne ke liye CORS allow karein
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connectors aur Indexer initialize karein
file_connector = UniversalFileConnector()
web_connector = WebPageConnector()
indexer = HybridIndexer()


class UrlIngestRequest(BaseModel):
  url: str


@app.get("/")
async def health_check():
  return {"status": "running", "message": "Universal RAG Server is Live!"}


# 1. File Upload & Training Endpoint (PDF, DOCX, TXT, CSV, Images)
@app.post("/ingest/file", response_model=IngestResponse)
async def ingest_file(file: UploadFile = File(...)):
  suffix = os.path.splitext(file.filename)[1]
  tmp_path = None

  try:
    # Uploaded file ko temporary folder mein save karein
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
      shutil.copyfileobj(file.file, tmp)
      tmp_path = tmp.name

    # Step 1: Parse file into UnifiedDocument
    docs = await file_connector.load(tmp_path)
    # Original filename metadata mein set karein
    for doc in docs:
      doc.metadata["source"] = file.filename

    # Step 2: Smart Chunking
    chunks = chunk_documents(docs)

    # Step 3: Index into Local Qdrant DB
    count = indexer.index_chunks(chunks)

    return IngestResponse(
        status="success", source=file.filename, chunks_indexed=count
    )
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"File ingest error: {str(e)}")
  finally:
    if tmp_path and os.path.exists(tmp_path):
      os.remove(tmp_path)


# 2. Web URL Ingestion Endpoint
@app.post("/ingest/url", response_model=IngestResponse)
async def ingest_url(request: UrlIngestRequest):
  try:
    docs = await web_connector.load(request.url)
    chunks = chunk_documents(docs)
    count = indexer.index_chunks(chunks)

    return IngestResponse(
        status="success", source=request.url, chunks_indexed=count
    )
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"URL ingest error: {str(e)}")


# 3. Chat & Agentic Routing Endpoint
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
  try:
    result = await run_rag_agent(request.query)
    return ChatResponse(
        answer=result["answer"],
        citations=[],  # Answer ke andar citations already included hain
        route_used=result["route_used"],
    )
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")
