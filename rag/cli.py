
import sys
import os
import time
import requests
import argparse

BASE_URL = "http://localhost:8001"

def ingest(file_path):
    url = f"{BASE_URL}/ingest"
    try:
        response = requests.post(url, json={"file_path": file_path})
        response.raise_for_status()
        data = response.json()
        print(f"Ingestion started. Task ID: {data['task_id']}")
        return data['task_id']
    except Exception as e:
        print(f"Error: {e}")
        return None

def check_status(task_id):
    url = f"{BASE_URL}/tasks/{task_id}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        print(f"Task Status: {data['status']}")
        return data['status']
    except Exception as e:
        print(f"Error: {e}")
        return None

def wait_for_completion(task_id):
    print(f"Waiting for task {task_id} to complete...")
    while True:
        status = check_status(task_id)
        if status in ["indexed", "failed"]:
            break
        time.sleep(2)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RAG CLI Tool")
    subparsers = parser.add_subparsers(dest="command")
    
    ingest_parser = subparsers.add_parser("ingest")
    ingest_parser.add_argument("file_path", help="Path to the file to ingest")
    
    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("task_id", help="Task ID to check")
    
    args = parser.parse_args()
    
    if args.command == "ingest":
        task_id = ingest(os.path.abspath(args.file_path))
        if task_id:
            wait_for_completion(task_id)
    elif args.command == "status":
        check_status(args.task_id)
    else:
        parser.print_help()
