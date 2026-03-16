
from core.db import SessionLocal, Document, Chunk, get_milvus_client
from sqlalchemy import func

def check_status():
    db = SessionLocal()
    try:
        print("=== SQLite Status ===")
        docs = db.query(Document).all()
        print(f"Total Documents: {len(docs)}")
        for doc in docs:
            print(f"Doc ID: {doc.id}")
            print(f"  Filename: {doc.filename}")
            print(f"  Status: {doc.status}")
            
            total_chunks = db.query(Chunk).filter(Chunk.doc_id == doc.id).count()
            pending_chunks = db.query(Chunk).filter(Chunk.doc_id == doc.id, Chunk.embedding_status == 'pending').count()
            indexed_chunks = db.query(Chunk).filter(Chunk.doc_id == doc.id, Chunk.embedding_status == 'indexed').count()
            failed_chunks = db.query(Chunk).filter(Chunk.doc_id == doc.id, Chunk.embedding_status == 'failed').count()
            
            print(f"  Total Chunks: {total_chunks}")
            print(f"  Pending Chunks: {pending_chunks}")
            print(f"  Indexed Chunks: {indexed_chunks}")
            print(f"  Failed Chunks: {failed_chunks}")

    finally:
        db.close()

    print("\n=== Milvus Status ===")
    try:
        client = get_milvus_client()
        if client.has_collection("rag_collection"):
            count = client.query(collection_name="rag_collection", filter="", output_fields=["count(*)"])
            # Milvus Lite might return different format or count() might be separate call
            # Let's try get_collection_stats or similar if available, or just query count
            res = client.query(collection_name="rag_collection", filter="id >= 0", output_fields=["count(*)"])
            # Actually standard query returns list of dicts.
            # But for count, maybe just insert count?
            # Let's just try to list some vectors
            res = client.query(collection_name="rag_collection", filter="id >= 0", limit=5)
            print(f"Sample query returned {len(res)} items")
            
            # Use query with count
            res_count = client.query(collection_name="rag_collection", filter="", output_fields=["count(*)"])
            print(f"Collection count query result: {res_count}")
        else:
            print("Collection 'rag_collection' does not exist.")
    except Exception as e:
        print(f"Milvus error: {e}")

if __name__ == "__main__":
    check_status()
