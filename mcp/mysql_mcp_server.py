import json
import os
import re
import sys
from typing import Any, Dict, List, Optional

import pymysql
from dotenv import load_dotenv

load_dotenv()


def _connect() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", ""),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def _is_safe_sql(sql: str) -> bool:
    trimmed = sql.strip().lower()
    if not trimmed.startswith("select"):
        return False
    forbidden = [
        r"\binsert\b",
        r"\bupdate\b",
        r"\bdelete\b",
        r"\bdrop\b",
        r"\btruncate\b",
        r"\balter\b",
        r"\bcreate\b",
        r"\bgrant\b",
        r"\brevoke\b",
    ]
    return not any(re.search(pattern, trimmed) for pattern in forbidden)


def mysql_ping() -> Dict[str, Any]:
    conn = None
    try:
        conn = _connect()
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            row = cursor.fetchone()
        return {"ok": True, "result": row}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        if conn:
            conn.close()


def mysql_query(sql: str, limit: int = 100) -> Dict[str, Any]:
    if not _is_safe_sql(sql):
        return {
            "ok": False,
            "error": "Only safe SELECT queries are allowed",
            "rows": [],
            "row_count": 0,
        }
    safe_limit = max(1, min(int(limit), 1000))
    final_sql = f"SELECT * FROM ({sql.rstrip().rstrip(';')}) AS t LIMIT {safe_limit}"
    conn = None
    try:
        conn = _connect()
        with conn.cursor() as cursor:
            cursor.execute(final_sql)
            rows = cursor.fetchall()
        return {"ok": True, "rows": rows, "row_count": len(rows)}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "rows": [], "row_count": 0}
    finally:
        if conn:
            conn.close()


def _read_message() -> Optional[Dict[str, Any]]:
    headers: Dict[str, str] = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        stripped = line.decode("utf-8").strip()
        if stripped == "":
            break
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    content_length = int(headers.get("content-length", "0"))
    if content_length <= 0:
        return None
    body = sys.stdin.buffer.read(content_length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def _write_message(payload: Dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\nContent-Type: application/json\r\n\r\n"
    sys.stdout.buffer.write(header.encode("utf-8"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def _tools_schema() -> List[Dict[str, Any]]:
    return [
        {
            "name": "mysql_ping",
            "description": "Check whether MySQL connection is available",
            "inputSchema": {"type": "object", "properties": {}, "required": []},
        },
        {
            "name": "mysql_query",
            "description": "Run safe readonly SELECT query on MySQL",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 1000},
                },
                "required": ["sql"],
            },
        },
    ]


def _tool_result(content: Any, is_error: bool = False) -> Dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(content, ensure_ascii=False)}],
        "isError": is_error,
    }


def _handle_request(message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    request_id = message.get("id")
    method = message.get("method")
    params = message.get("params", {})
    if request_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "mysql-mcp-server", "version": "0.1.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": _tools_schema()}}
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {}) or {}
        if name == "mysql_ping":
            result = mysql_ping()
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": _tool_result(result, is_error=not result.get("ok", False)),
            }
        if name == "mysql_query":
            sql = arguments.get("sql", "")
            limit = arguments.get("limit", 100)
            result = mysql_query(sql=sql, limit=limit)
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": _tool_result(result, is_error=not result.get("ok", False)),
            }
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32601, "message": f"Tool not found: {name}"},
        }
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_server() -> None:
    while True:
        message = _read_message()
        if message is None:
            break
        response = _handle_request(message)
        if response is not None:
            _write_message(response)


if __name__ == "__main__":
    run_server()
