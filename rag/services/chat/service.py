from core.db import get_milvus_client, Document, SessionLocal
from core.llm import get_embeddings, get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from core.logger import get_logger
import time

logger = get_logger("chat_service")

class ChatService:
    @staticmethod
    def chat(query: str, history: list = []):
        start_time = time.time()
        logger.info(f"Received query: '{query}'")
        
        # 1. Embed Query
        logger.info("Embedding query...")
        embeddings = get_embeddings()
        query_vector = embeddings.embed_query(query)
        logger.info(f"Query embedded. Vector dimension: {len(query_vector)}")

        # 2. Search Milvus
        client = get_milvus_client()
        # Ensure collection exists
        if not client.has_collection("rag_collection"):
             logger.warning("Milvus collection 'rag_collection' not found.")
             return {"answer": "Knowledge base is empty. Please ingest some documents first.", "sources": []}

        logger.info("Searching Milvus for top 5 relevant chunks...")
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
            logger.info(f"Found {len(search_res[0])} relevant chunks.")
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
                    logger.error(f"Error fetching documents from SQLite: {e}")
                finally:
                    db.close()

            for i, hit in enumerate(search_res[0]):
                entity = hit['entity']
                text = entity.get('text', '')
                distance = hit['distance']
                
                doc_id = entity.get('doc_id')
                filename = entity.get('filename') or doc_map.get(doc_id, "Unknown")
                page = entity.get('page', 'N/A')
                
                logger.info(f"Rank {i+1}: {filename} (Page {page}) - Score: {distance:.4f}")
                # logger.debug(f"Chunk Text: {text[:100]}...") # Optional debug log
                
                context_text += f"{text}\n\n"
                
                # Deduplicate sources for display
                source_key = f"{filename}-{page}"
                
                if source_key not in unique_sources:
                    unique_sources.add(source_key)
                    sources.append({
                        "filename": filename,
                        "page": page,
                        "score": distance
                    })

        if not context_text:
             logger.info("No relevant context found.")
             return {"answer": "I couldn't find any relevant information in the knowledge base.", "sources": []}

        # 4. LLM
        logger.info("Calling LLM...")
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
        # logger.info(f"Constructed Prompt:\n{prompt.format(context=context_text, history=history_text, question=query)}")
        
        chain = prompt | llm | StrOutputParser()
        
        answer = chain.invoke({"context": context_text, "history": history_text, "question": query})
        
        elapsed = time.time() - start_time
        logger.info(f"LLM Response received. Total time: {elapsed:.2f}s")
        logger.info(f"Answer: {answer[:100]}...")
        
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
