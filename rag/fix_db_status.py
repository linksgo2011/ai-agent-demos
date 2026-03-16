
from core.db import SessionLocal, Document, Chunk

def fix_stuck_documents():
    db = SessionLocal()
    try:
        # Find documents that are 'processing' but have no pending chunks
        docs = db.query(Document).filter(Document.status == 'processing').all()
        for doc in docs:
            pending_count = db.query(Chunk).filter(
                Chunk.doc_id == doc.id, 
                Chunk.embedding_status == 'pending'
            ).count()
            
            if pending_count == 0:
                print(f"Fixing document {doc.id} ({doc.filename}): processing -> indexed")
                doc.status = 'indexed'
        
        db.commit()
        print("Done.")
    finally:
        db.close()

if __name__ == "__main__":
    fix_stuck_documents()
