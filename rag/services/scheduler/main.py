
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import uvicorn
import asyncio
from contextlib import asynccontextmanager
from core.db import init_db, init_milvus
from services.scheduler.service import IngestionService, VectorizationService

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    # Start background vectorization loop
    task = asyncio.create_task(VectorizationService.start_worker())
    yield
    # Shutdown
    task.cancel()

app = FastAPI(lifespan=lifespan)

class IngestRequest(BaseModel):
    file_path: str

@app.post("/ingest")
async def ingest_document(request: IngestRequest, background_tasks: BackgroundTasks):
    try:
        doc_id = IngestionService.register_document(request.file_path)
        background_tasks.add_task(IngestionService.process_document, doc_id, request.file_path)
        return {"task_id": doc_id, "status": "processing"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    status = IngestionService.get_document_status(task_id)
    if not status:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": status}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
