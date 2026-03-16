
import os
import hashlib
from datetime import datetime
import asyncio
from sqlalchemy.orm import Session
from core.db import SessionLocal, Document, Chunk, get_milvus_client, init_milvus
from core.llm import get_embeddings
from langchain_community.document_loaders import UnstructuredEPubLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

class IngestionService:
    @staticmethod
    def calculate_file_hash(file_path: str) -> str:
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            buf = f.read()
            hasher.update(buf)
        return hasher.hexdigest()

    @staticmethod
    def register_document(file_path: str) -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        file_hash = IngestionService.calculate_file_hash(file_path)
        filename = os.path.basename(file_path)
        
        db: Session = SessionLocal()
        try:
            # Check duplicates
            existing_doc = db.query(Document).filter(Document.file_hash == file_hash).first()
            if existing_doc:
                return existing_doc.id
                
            new_doc = Document(
                filename=filename,
                file_path=file_path,
                file_hash=file_hash,
                status="pending"
            )
            db.add(new_doc)
            db.commit()
            db.refresh(new_doc)
            return new_doc.id
        finally:
            db.close()

    @staticmethod
    def process_document(doc_id: str, file_path: str):
        db: Session = SessionLocal()
        try:
            doc = db.query(Document).filter(Document.id == doc_id).first()
            if not doc:
                return
                
            doc.status = "processing"
            db.commit()
            
            # Load and Split
            loader = UnstructuredEPubLoader(file_path)
            data = loader.load()
            
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            splits = text_splitter.split_documents(data)
            
            # Save Chunks
            for split in splits:
                chunk = Chunk(
                    doc_id=doc_id,
                    content=split.page_content,
                    metadata_=split.metadata,
                    token_count=len(split.page_content.split()), # Rough estimate
                    embedding_status="pending"
                )
                db.add(chunk)
            
            db.commit()
            
        except Exception as e:
            print(f"Error processing document {doc_id}: {e}")
            doc.status = "failed"
            db.commit()
        finally:
            db.close()

    @staticmethod
    def get_document_status(doc_id: str) -> str:
        db: Session = SessionLocal()
        try:
            doc = db.query(Document).filter(Document.id == doc_id).first()
            return doc.status if doc else None
        finally:
            db.close()

class VectorizationService:
    @staticmethod
    async def start_worker():
        print("Starting Vectorization Worker...")
        # init_milvus() # Initialize Milvus collection on worker start - MOVED TO PROCESS LOOP TO AVOID BLOCKING
        while True:
            try:
                try:
                    init_milvus()
                    # If successful, we can break or just continue to process
                    # But if init_milvus() is just ensuring collection exists, it's fine to call it once.
                    # Let's just catch error.
                except Exception as e:
                    print(f"Milvus init failed (retrying): {e}")
                    await asyncio.sleep(5)
                    continue

                await VectorizationService.process_pending_chunks()
            except Exception as e:
                print(f"Vectorization worker error: {e}")
            await asyncio.sleep(5) # Poll every 5 seconds

    @staticmethod
    async def process_pending_chunks():
        db: Session = SessionLocal()
        try:
            # Get pending chunks (limit batch size)
            chunks = db.query(Chunk).filter(Chunk.embedding_status == "pending").limit(10).all()
            if not chunks:
                return

            texts = [chunk.content for chunk in chunks]
            embeddings_model = get_embeddings()
            embeddings = embeddings_model.embed_documents(texts)
            
            milvus_client = get_milvus_client()
            data = []
            
            for i, chunk in enumerate(chunks):
                data.append({
                    "id": i, # Milvus auto_id is True, but we need to match order? No, insert returns ids.
                             # Actually with auto_id=True, we don't provide ID. 
                             # But we need to link back to SQLite ID for retrieval.
                             # Let's use SQLite UUID as a field in Milvus or just store text in Milvus?
                             # Standard RAG: Milvus stores Vector + Text + Metadata.
                    "vector": embeddings[i],
                    "text": chunk.content,
                    "chunk_id": chunk.id,
                    "doc_id": chunk.doc_id,
                    **chunk.metadata_
                })
                
            # Insert into Milvus
            # Note: Milvus Lite might have limitations on schema.
            # Simplified: Let's assume we just insert and get IDs, but for RAG we need to retrieve text.
            # We'll rely on Milvus to store the scalar fields "text", "chunk_id", "doc_id"
            
            # Dynamic schema handling in Milvus Client (pymilvus high level API)
            milvus_client.insert(collection_name="rag_collection", data=data)
            
            # Update status
            for chunk in chunks:
                chunk.embedding_status = "indexed"
            
            # Flush changes to DB so the query below sees updated statuses
            db.flush()
            
            # Check if all chunks for a doc are indexed
            doc_ids = set(chunk.doc_id for chunk in chunks)
            for doc_id in doc_ids:
                pending_count = db.query(Chunk).filter(
                    Chunk.doc_id == doc_id, 
                    Chunk.embedding_status == "pending"
                ).count()
                if pending_count == 0:
                    doc = db.query(Document).filter(Document.id == doc_id).first()
                    doc.status = "indexed"
            
            db.commit()
            print(f"Processed {len(chunks)} chunks.")
            
        finally:
            db.close()
