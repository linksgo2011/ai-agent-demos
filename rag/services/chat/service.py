from core.db import get_milvus_client, Document, SessionLocal
from core.llm import get_embeddings, get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class ChatService:
    @staticmethod
    def chat(query: str, history: list = []):
        # 1. Embed Query
        embeddings = get_embeddings()
        query_vector = embeddings.embed_query(query)

        # 2. Search Milvus
        client = get_milvus_client()
        # Ensure collection exists
        if not client.has_collection("rag_collection"):
             return {"answer": "Knowledge base is empty. Please ingest some documents first.", "sources": []}

        search_res = client.search(
            collection_name="rag_collection",
            data=[query_vector],
            limit=5,
            output_fields=["text", "doc_id", "chunk_id", "filename", "page"]
        )
        
        # 3. Context
        context_text = ""
        sources = []
        unique_sources = set()
        
        if search_res:
            # Collect doc_ids to fetch filenames if missing
            doc_ids = set()
            for hit in search_res[0]:
                if 'doc_id' in hit['entity']:
                    doc_ids.add(hit['entity']['doc_id'])
            
            # Fetch filenames from SQLite
            doc_map = {}
            if doc_ids:
                db = SessionLocal()
                try:
                    docs = db.query(Document).filter(Document.id.in_(doc_ids)).all()
                    for d in docs:
                        doc_map[d.id] = d.filename
                except Exception as e:
                    print(f"Error fetching documents: {e}")
                finally:
                    db.close()

            for hit in search_res[0]:
                entity = hit['entity']
                text = entity.get('text', '')
                context_text += f"{text}\n\n"
                
                # Deduplicate sources for display
                doc_id = entity.get('doc_id')
                filename = entity.get('filename') or doc_map.get(doc_id, "Unknown")
                source_key = f"{filename}-{entity.get('page', 'N/A')}"
                
                if source_key not in unique_sources:
                    unique_sources.add(source_key)
                    sources.append({
                        "filename": filename,
                        "page": entity.get("page", "N/A"),
                        "score": hit['distance']
                    })

        if not context_text:
             return {"answer": "I couldn't find any relevant information in the knowledge base.", "sources": []}

        # 4. LLM
        llm = get_llm()
        
        # Format history for context (optional, simple version for now)
        history_text = ""
        if history:
            history_text = "Conversation History:\n" + "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-5:]]) + "\n\n"

        template = """Answer the question based only on the following context:
{context}

{history}
Question: {question}
"""
        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | llm | StrOutputParser()
        
        answer = chain.invoke({"context": context_text, "history": history_text, "question": query})
        
        return {"answer": answer, "sources": sources}

    @staticmethod
    def get_documents():
        db = SessionLocal()
        try:
            documents = db.query(Document).all()
            return [
                {
                    "id": doc.id,
                    "filename": doc.filename,
                    "status": doc.status,
                    "created_at": doc.created_at.isoformat()
                }
                for doc in documents
            ]
        finally:
            db.close()
