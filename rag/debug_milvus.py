
import os
import sys

print(f"Python: {sys.version}")
try:
    import milvus_lite
    print(f"milvus-lite version: {milvus_lite.__version__}")
    print(f"milvus-lite location: {milvus_lite.__file__}")
except ImportError as e:
    print(f"milvus-lite import failed: {e}")

try:
    import pymilvus
    print(f"pymilvus version: {pymilvus.__version__}")
except ImportError as e:
    print(f"pymilvus import failed: {e}")

from pymilvus import MilvusClient

db_file = "./milvus_test_lite.db"
if os.path.exists(db_file):
    os.remove(db_file)
    print(f"Removed {db_file}")

try:
    print(f"Attempting to create MilvusClient with uri={db_file}")
    client = MilvusClient(uri=db_file)
    print("Success!")
except Exception as e:
    print(f"Failed: {e}")
