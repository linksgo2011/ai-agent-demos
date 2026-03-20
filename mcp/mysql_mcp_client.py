import json
import os
import subprocess
from itertools import count
from typing import Any, Dict, Optional

from dotenv import load_dotenv

load_dotenv()


def _write_message(stdin, payload: Dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\nContent-Type: application/json\r\n\r\n"
    stdin.write(header.encode("utf-8"))
    stdin.write(body)
    stdin.flush()


def _read_message(stdout) -> Optional[Dict[str, Any]]:
    headers: Dict[str, str] = {}
    while True:
        line = stdout.readline()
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
    body = stdout.read(content_length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def _call(proc: subprocess.Popen, req_id: int, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
    request = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
    _write_message(proc.stdin, request)
    response = _read_message(proc.stdout)
    if response is None:
        raise RuntimeError("No response from MCP server")
    return response


def run() -> None:
    server_script = os.getenv("MCP_SERVER_SCRIPT", "mysql_mcp_server.py")
    working_dir = os.path.dirname(os.path.abspath(__file__))
    server_path = (
        server_script
        if os.path.isabs(server_script)
        else os.path.join(working_dir, server_script)
    )
    proc = subprocess.Popen(
        ["python3", server_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=os.environ.copy(),
    )
    request_ids = count(1)
    try:
        init_resp = _call(
            proc,
            next(request_ids),
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "mysql-mcp-client", "version": "0.1.0"},
            },
        )
        print("Initialize result:")
        print(json.dumps(init_resp, ensure_ascii=False, indent=2))

        _write_message(
            proc.stdin,
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
        )

        tools_resp = _call(proc, next(request_ids), "tools/list", {})
        print("\nAvailable tools:")
        print(json.dumps(tools_resp, ensure_ascii=False, indent=2))

        ping_resp = _call(
            proc,
            next(request_ids),
            "tools/call",
            {"name": "mysql_ping", "arguments": {}},
        )
        print("\nmysql_ping result:")
        print(json.dumps(ping_resp, ensure_ascii=False, indent=2))

        sql = os.getenv("MCP_DEMO_SQL", "SELECT NOW() AS now_time")
        query_resp = _call(
            proc,
            next(request_ids),
            "tools/call",
            {"name": "mysql_query", "arguments": {"sql": sql, "limit": 20}},
        )
        print("\nmysql_query result:")
        print(json.dumps(query_resp, ensure_ascii=False, indent=2))
    finally:
        if proc.stdin:
            proc.stdin.close()
        if proc.stdout:
            proc.stdout.close()
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=2)


if __name__ == "__main__":
    run()
