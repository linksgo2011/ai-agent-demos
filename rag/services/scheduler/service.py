
import os
import asyncio
from core.db import SessionLocal, Document, Chunk, init_milvus, get_milvus_client
from core.storage import get_file_hash, save_upload_file
from core.llm import get_embeddings
from langchain_community.document_loaders import UnstructuredEPubLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.logger import get_logger

logger = get_logger("scheduler")

class IngestionService:
    @staticmethod
    def register_document(file_path: str):
        logger.info(f"Received ingestion request for: {file_path}")
        db = SessionLocal()
        try:
            # Check for existing document
            file_hash = get_file_hash(file_path)
            existing = db.query(Document).filter(Document.file_hash == file_hash).first()
            if existing:
                logger.info(f"Document already exists (ID: {existing.id}). Returning existing record.")
                return existing.id, "exists"
            
            filename = os.path.basename(file_path)
            new_doc = Document(
                filename=filename,
                file_path=file_path,
                file_hash=file_hash,
                status="pending"
            )
            db.add(new_doc)
            db.commit()
            db.refresh(new_doc)
            logger.info(f"Registered new document: {filename} (ID: {new_doc.id})")
            return new_doc.id, "created"
        except Exception as e:
            logger.error(f"Error registering document: {e}")
            raise e
        finally:
            db.close()

    @staticmethod
    def process_document(doc_id: str):
        logger.info(f"Starting processing for Document ID: {doc_id}")
        db = SessionLocal()
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            logger.error(f"Document ID {doc_id} not found.")
            db.close()
            return

        try:
            doc.status = "processing"
            db.commit()
            
            # 1. Load
            logger.info(f"Loading file: {doc.file_path}")
            loader = UnstructuredEPubLoader(doc.file_path)
            data = loader.load()
            logger.info(f"Loaded {len(data)} pages/sections from {doc.filename}")
            
            # 2. Split
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            chunks = text_splitter.split_documents(data)
            logger.info(f"Split document into {len(chunks)} chunks (Size: 500, Overlap: 50)")
            
            # 3. Store Chunks in SQLite
            logger.info(f"Storing {len(chunks)} chunks to SQLite...")
            for i, chunk in enumerate(chunks):
                db_chunk = Chunk(
                    doc_id=doc.id,
                    content=chunk.page_content,
                    metadata_=chunk.metadata,
                    token_count=len(chunk.page_content.split()), # Simple estimation
                    embedding_status="pending"
                )
                db.add(db_chunk)
            
            db.commit()
            logger.info(f"Successfully stored {len(chunks)} chunks for {doc.filename}")
            
        except Exception as e:
            logger.error(f"Error processing document {doc_id}: {e}")
            doc.status = "failed"
            db.commit()
        finally:
            db.close()

class VectorizationService:
    @staticmethod
    async def process_pending_chunks():
        db = SessionLocal()
        try:
            # Get pending chunks (limit to avoid memory issues)
            chunks = db.query(Chunk).filter(Chunk.embedding_status == "pending").limit(10).all()
            
            if not chunks:
                return

            logger.info(f"Found {len(chunks)} pending chunks to vectorize.")
            
            # Group by document to optimize embedding calls if needed, 
            # but for simplicity, we process batch
            texts = [chunk.content for chunk in chunks]
            
            # Generate Embeddings
            logger.info(f"Generating embeddings for {len(texts)} chunks...")
            embeddings_model = get_embeddings()
            vectors = embeddings_model.embed_documents(texts)
            logger.info(f"Generated {len(vectors)} vectors. Dimension: {len(vectors[0])}")
            
            # Prepare data for Milvus
            data = []
            for i, chunk in enumerate(chunks):
                data.append({
                    "vector": vectors[i],
                    "text": chunk.content,
                    "doc_id": chunk.doc_id,
                    "chunk_id": chunk.id,
                    "filename": chunk.document.filename, # Access via relationship
                    "page": chunk.metadata_.get("page_number", "N/A") if chunk.metadata_ else "N/A"
                })
            
            # Insert into Milvus
            client = get_milvus_client()
            res = client.insert(collection_name="rag_collection", data=data)
            logger.info(f"Inserted {len(data)} vectors into Milvus. Insert Result: {res}")
            
            # Update Chunk Status
            for chunk in chunks:
                chunk.embedding_status = "indexed"
            db.flush() # Flush changes to DB so query sees updated statuses
            
            # Check if all chunks for these documents are done
            doc_ids = set(chunk.doc_id for chunk in chunks)
            for doc_id in doc_ids:
                pending_count = db.query(Chunk).filter(
                    Chunk.doc_id == doc_id, 
                    Chunk.embedding_status == "pending"
                ).count()
                
                if pending_count == 0:
                    doc = db.query(Document).filter(Document.id == doc_id).first()
                    if doc:
                        doc.status = "indexed"
                        logger.info(f"All chunks indexed for Document {doc.filename} (ID: {doc.id}). Status updated to 'indexed'.")
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error in vectorization worker: {e}")
        finally:
            db.close()

    @staticmethod
    async def start_worker():
        logger.info("Starting Vectorization Worker...")
        milvus_initialized = False
        while True:
            try:
                if not milvus_initialized:
                    try:
                        init_milvus()
                        milvus_initialized = True
                        logger.info("Milvus initialized successfully.")
                    except Exception as e:
                        logger.warning(f"Milvus init failed (retrying): {e}")
                        await asyncio.sleep(5)
                        continue

                await VectorizationService.process_pending_chunks()
            except Exception as e:
                logger.error(f"Vectorization worker loop error: {e}")
                # Optional: Reset initialization on connection errors if needed
            await asyncio.sleep(5) # Poll every 5 seconds
