
import os
from core.config import settings
from pymilvus import MilvusClient

print(f"MILVUS_URI: '{settings.MILVUS_URI}'")

try:
    # Try with relative path
    print("Trying relative path './milvus_demo.db'")
    client = MilvusClient(uri="./milvus_demo.db")
    print("MilvusClient created successfully with relative path")
except Exception as e:
    print(f"Error creating MilvusClient with relative path: {e}")

try:
    print("Trying absolute path")
    client = MilvusClient(uri=settings.MILVUS_URI)
    print("MilvusClient created successfully with absolute path")
except Exception as e:
    print(f"Error creating MilvusClient with absolute path: {e}")
