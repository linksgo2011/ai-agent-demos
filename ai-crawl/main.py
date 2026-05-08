import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()

CRAWL_ENDPOINT = "https://run.xcrawl.com/v1/crawl"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="xCrawl AI 爬虫平台 Demo")
    parser.add_argument("--url", required=True, help="起始抓取 URL")
    parser.add_argument("--api-key", default="", help="xCrawl API Key，不传则读取 XCRAWL_API_KEY")
    parser.add_argument("--formats", default="markdown,summary", help="输出格式，逗号分隔")
    parser.add_argument("--limit", type=int, default=10, help="最多抓取页面数量")
    parser.add_argument("--max-depth", type=int, default=2, help="抓取深度")
    parser.add_argument("--include", action="append", default=[], help="URL include 规则，可重复传参")
    parser.add_argument("--exclude", action="append", default=[], help="URL exclude 规则，可重复传参")
    parser.add_argument("--include-subdomains", action="store_true", help="是否抓取子域名")
    parser.add_argument("--include-entire-domain", action="store_true", help="是否抓取整个域名")
    parser.add_argument("--include-external-links", action="store_true", help="是否抓取外链")
    parser.add_argument("--device", choices=["desktop", "mobile"], default="desktop", help="抓取设备类型")
    parser.add_argument("--locale", default="zh-CN,zh;q=0.9,en;q=0.8", help="请求语言")
    parser.add_argument(
        "--js-render",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="是否启用 JS 渲染（支持 --js-render / --no-js-render）",
    )
    parser.add_argument("--json-prompt", default="", help="结构化提取提示词，仅 json 格式时生效")
    parser.add_argument("--json-schema-path", default="", help="JSON Schema 文件路径")
    parser.add_argument("--poll-interval", type=float, default=2.0, help="轮询间隔秒数")
    parser.add_argument("--timeout", type=int, default=180, help="轮询超时时间秒数")
    parser.add_argument("--save", default="output/crawl_result.json", help="结果保存路径")
    parser.add_argument("--markdown-dir", default="", help="markdown 文件输出目录，默认在 save 同级目录下")
    parser.add_argument("--dry-run", action="store_true", help="只打印请求参数，不实际调用")
    return parser.parse_args()


def _headers(api_key: str) -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


def _load_json_schema(path_text: str) -> Dict[str, Any]:
    if not path_text:
        return {}
    path = Path(path_text).expanduser().resolve()
    if not path.exists():
        raise RuntimeError(f"JSON Schema 文件不存在: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _build_payload(args: argparse.Namespace) -> Dict[str, Any]:
    formats = [item.strip() for item in args.formats.split(",") if item.strip()]
    if not formats:
        raise RuntimeError("formats 不能为空")
    output: Dict[str, Any] = {"formats": formats}
    if "json" in formats and args.json_prompt:
        output["json"] = {"prompt": args.json_prompt}
        schema = _load_json_schema(args.json_schema_path)
        if schema:
            output["json"]["json_schema"] = schema
    crawler: Dict[str, Any] = {
        "limit": max(1, args.limit),
        "max_depth": max(1, args.max_depth),
        "include_subdomains": args.include_subdomains,
        "include_entire_domain": args.include_entire_domain,
        "include_external_links": args.include_external_links,
    }
    include = [item.strip() for item in args.include if item.strip()]
    exclude = [item.strip() for item in args.exclude if item.strip()]
    if include:
        crawler["include"] = include
    if exclude:
        crawler["exclude"] = exclude
    return {
        "url": args.url,
        "crawler": crawler,
        "request": {
            "locale": args.locale,
            "device": args.device,
            "only_main_content": True,
            "block_ads": True,
            "skip_tls_verification": True,
        },
        "js_render": {
            "enabled": bool(args.js_render),
            "wait_until": "load",
        },
        "output": output,
    }


def create_crawl(api_key: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    response = requests.post(CRAWL_ENDPOINT, headers=_headers(api_key), json=payload, timeout=30)
    if response.status_code >= 400:
        raise RuntimeError(f"创建爬虫任务失败: HTTP {response.status_code} {response.text}")
    data = response.json()
    if not data.get("crawl_id"):
        raise RuntimeError(f"创建爬虫任务失败: 响应缺少 crawl_id: {data}")
    return data


def get_crawl_result(api_key: str, crawl_id: str) -> Dict[str, Any]:
    url = f"{CRAWL_ENDPOINT}/{crawl_id}"
    response = requests.get(url, headers=_headers(api_key), timeout=30)
    if response.status_code >= 400:
        raise RuntimeError(f"获取任务结果失败: HTTP {response.status_code} {response.text}")
    return response.json()


def wait_for_result(api_key: str, crawl_id: str, poll_interval: float, timeout_seconds: int) -> Dict[str, Any]:
    start = time.time()
    while True:
        result = get_crawl_result(api_key=api_key, crawl_id=crawl_id)
        status = result.get("status", "unknown")
        completed = result.get("completed", 0)
        total = result.get("total", 0)
        print(f"[轮询] status={status} completed={completed} total={total}")
        if status in {"completed", "failed"}:
            return result
        if time.time() - start > timeout_seconds:
            raise TimeoutError(f"轮询超时: {timeout_seconds}s，crawl_id={crawl_id}")
        time.sleep(max(0.2, poll_interval))


def save_result(path_text: str, result: Dict[str, Any]) -> Path:
    path = Path(path_text).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _slugify_filename(value: str) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", (value or "").strip(), flags=re.UNICODE)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned[:80] if cleaned else "page"


def export_markdown_files(result: Dict[str, Any], markdown_dir_arg: str, save_path: Path) -> List[Path]:
    data: List[Dict[str, Any]] = result.get("data", []) or []
    if markdown_dir_arg:
        markdown_dir = Path(markdown_dir_arg).expanduser().resolve()
    else:
        markdown_dir = save_path.parent / "markdown"
    markdown_dir.mkdir(parents=True, exist_ok=True)
    exported: List[Path] = []
    for index, item in enumerate(data, start=1):
        markdown = item.get("markdown")
        if not isinstance(markdown, str) or not markdown.strip():
            continue
        metadata = item.get("metadata", {}) or {}
        title = str(metadata.get("title", "")).strip()
        source_url = str(metadata.get("url") or metadata.get("sourceURL") or "").strip()
        if title:
            base = _slugify_filename(title)
        elif source_url:
            parsed = urlparse(source_url)
            raw = (parsed.netloc + parsed.path).strip("/") or parsed.netloc or f"page_{index:03d}"
            base = _slugify_filename(raw)
        else:
            base = f"page_{index:03d}"
        digest = hashlib.md5((source_url or title or str(index)).encode("utf-8")).hexdigest()[:8]
        file_path = markdown_dir / f"{index:03d}_{base}_{digest}.md"
        file_path.write_text(markdown, encoding="utf-8")
        exported.append(file_path)
    return exported


def print_preview(result: Dict[str, Any]) -> None:
    status = result.get("status")
    data: List[Dict[str, Any]] = result.get("data", []) or []
    print(f"任务状态: {status}")
    print(f"结果条数: {len(data)}")
    if not data:
        return
    first = data[0]
    metadata = first.get("metadata", {}) or {}
    print(f"首条标题: {metadata.get('title', 'N/A')}")
    if "summary" in first and isinstance(first["summary"], str):
        print(f"首条摘要: {first['summary'][:200]}")
    elif "markdown" in first and isinstance(first["markdown"], str):
        snippet = first["markdown"].replace("\n", " ")[:200]
        print(f"首条正文片段: {snippet}")


def main() -> None:
    args = parse_args()
    api_key = (args.api_key or os.getenv("XCRAWL_API_KEY", "")).strip()
    if not api_key and not args.dry_run:
        raise RuntimeError("缺少 API Key，请通过 --api-key 或 XCRAWL_API_KEY 提供")
    payload = _build_payload(args)
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    created = create_crawl(api_key=api_key, payload=payload)
    crawl_id = created["crawl_id"]
    print(f"任务已创建: crawl_id={crawl_id}, status={created.get('status')}")
    result = wait_for_result(
        api_key=api_key,
        crawl_id=crawl_id,
        poll_interval=args.poll_interval,
        timeout_seconds=args.timeout,
    )
    output_path = save_result(args.save, result)
    markdown_files = export_markdown_files(result=result, markdown_dir_arg=args.markdown_dir, save_path=output_path)
    print_preview(result)
    print(f"结果已保存: {output_path}")
    if markdown_files:
        print(f"Markdown 已导出: {len(markdown_files)} 个，目录: {markdown_files[0].parent}")
    else:
        print("Markdown 导出: 本次结果中无 markdown 字段")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"错误: {error}", file=sys.stderr)
        sys.exit(1)
