"""只读 Data360 MCP 探针；Python 3.10+ 和系统 curl 即可运行。

运行：python code/econ-mcp-probe.py
本脚本不调用模型、不登录账户，遵守系统已有代理设置。
每次运行写入一个新的目录，不覆盖本系列附带的原始证据。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ENDPOINT = "https://maimcpext.worldbank.org/ext/data360/mcp"
PROTOCOL = "2025-03-26"  # 本轮实际协商成功的协议版本，不声称为最新版本。
ROOT = Path(__file__).resolve().parents[1]
STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
OUT = ROOT / "results" / "econ" / ("remote-" + STAMP)
ALLOWED = {"data360_search_indicators", "data360_get_metadata",
           "data360_get_disaggregation", "data360_get_data",
           "data360_find_codelist_value"}


def decode_response(body: str, expected_id: int | None = None) -> dict | None:
    """兼容普通 JSON 与 SSE；工具调用时按请求 id 找到对应响应。"""
    if not body.strip():
        return None
    if body.lstrip().startswith("{"):
        return json.loads(body)
    messages = []
    for block in body.replace("\r\n", "\n").split("\n\n"):
        chunks = [line[5:].strip() for line in block.splitlines()
                  if line.startswith("data:")]
        if chunks:
            messages.append(json.loads("\n".join(chunks)))
    for message in messages:
        if expected_id is None or message.get("id") == expected_id:
            return message
    raise ValueError("响应没有匹配的 JSON-RPC 数据，检查已保存的正文。")


def request(name: str, payload: dict, session: str | None = None) -> tuple[dict | None, str | None]:
    """保存请求、响应和校验值；失败即停止，不隐式更换网络路径。"""
    curl = shutil.which("curl.exe") or shutil.which("curl")
    if not curl:
        raise RuntimeError("未找到 curl。Windows 请确认系统 curl.exe 可用。")
    OUT.mkdir(parents=True, exist_ok=True)
    request_file = OUT / f"{name}.request.json"
    response_file = OUT / f"{name}.response.txt"
    header_file = OUT / f"{name}.headers.txt"
    if request_file.exists():
        raise FileExistsError(f"证据文件已存在，不覆盖：{request_file}")
    request_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    cmd = [curl, "--silent", "--show-error", "--max-time", "30", ENDPOINT,
           "--header", "Content-Type: application/json",
           "--header", "Accept: application/json, text/event-stream",
           "--header", "MCP-Protocol-Version: " + PROTOCOL,
           "--data-binary", "@" + str(request_file),
           "--dump-header", str(header_file), "--output", str(response_file),
           "--write-out", "%{http_code}"]
    if session:
        cmd += ["--header", "Mcp-Session-Id: " + session]
    run = subprocess.run(cmd, capture_output=True, text=True)
    body = response_file.read_bytes() if response_file.exists() else b""
    headers = header_file.read_text(encoding="utf-8", errors="replace") if header_file.exists() else ""
    # 取出会话标识供本次进程使用；不把服务器 Cookie 或会话标识留在交付物中。
    for line in headers.splitlines():
        if line.lower().startswith("mcp-session-id:"):
            session = line.split(":", 1)[1].strip()
    safe_headers = [line for line in headers.splitlines()
                    if not line.lower().startswith(("set-cookie:", "mcp-session-id:"))]
    header_file.write_text("\n".join(safe_headers) + "\n", encoding="utf-8")
    record = {"url": ENDPOINT, "method": "POST", "http_status": run.stdout.strip(),
              "curl_exit_code": run.returncode, "stderr": run.stderr,
              "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "body_bytes": len(body), "body_sha256": hashlib.sha256(body).hexdigest()}
    (OUT / f"{name}.receipt.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(name, "HTTP", run.stdout.strip(), "bytes", len(body))
    if run.returncode or not run.stdout.strip().startswith("2"):
        raise RuntimeError(f"请求失败，查看收据：{OUT / (name + '.receipt.json')}")
    result = decode_response(body.decode("utf-8"), payload.get("id"))
    if result and result.get("error"):
        raise RuntimeError(f"JSON-RPC 错误：{result['error']}")
    return result, session


def initialize() -> str | None:
    """按协议先初始化，再发送初始化完成通知。"""
    init, session = request("01-initialize", {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": PROTOCOL, "capabilities": {},
                   "clientInfo": {"name": "lianxh-readonly-check", "version": "1.0"}}})
    if not init or init.get("result", {}).get("protocolVersion") != PROTOCOL:
        raise RuntimeError("服务未接受本脚本的协议版本，需重新核对官方说明。")
    request("02-initialized", {"jsonrpc": "2.0", "method": "notifications/initialized"}, session)
    return session


def list_tools(session: str | None) -> list[dict]:
    """读取工具列表；如服务分页，按 nextCursor 继续，而非把第一页当全集。"""
    tools, cursor = [], None
    for page in range(20):
        payload = {"jsonrpc": "2.0", "id": 20 + page, "method": "tools/list"}
        if cursor:
            payload["params"] = {"cursor": cursor}
        listed, _ = request(f"03-tools-list-{page:02d}", payload, session)
        if not listed or "result" not in listed:
            raise RuntimeError("工具列表请求没有 result。")
        tools.extend(listed["result"]["tools"])
        cursor = listed["result"].get("nextCursor")
        if not cursor:
            break
    else:
        raise RuntimeError("工具分页超过本例上限，请检查服务。")
    (OUT / "tools.json").write_text(json.dumps(tools, ensure_ascii=False, indent=2), encoding="utf-8")
    print("工具数:", len(tools))
    return tools


def call_tool(name: str, tool: str, arguments: dict, request_id: int,
              session: str | None) -> dict:
    """同时检查传输层、协议层、MCP 工具层和 Data360 业务错误。"""
    if tool not in ALLOWED:
        raise ValueError("本演示只允许指定的只读检索工具。")
    response, _ = request(name, {
        "jsonrpc": "2.0", "id": request_id, "method": "tools/call",
        "params": {"name": tool, "arguments": arguments}}, session)
    result = (response or {}).get("result", {})
    if result.get("isError"):
        raise RuntimeError("MCP 工具返回 isError=true，不能将正文解释为数据。")
    content = result.get("structuredContent")
    if content is None:
        texts = [item["text"] for item in result.get("content", []) if item.get("type") == "text"]
        content = json.loads("\n".join(texts))
    if content.get("error"):
        raise RuntimeError(f"Data360 业务错误：{content['error']}")
    if content.get("failed_validation"):
        raise RuntimeError(f"服务报告参数问题：{content['failed_validation']}")
    return content


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--call", choices=sorted(ALLOWED))
    parser.add_argument("--args", default="{}", help="与当前工具 schema 一致的 JSON 参数")
    args = parser.parse_args()
    session = initialize()
    tools = list_tools(session)
    print("工具名称:", ", ".join(tool["name"] for tool in tools))
    if args.call:
        if args.call not in {tool["name"] for tool in tools}:
            raise RuntimeError("指定工具不在服务当前返回的工具列表中。")
        content = call_tool("04-tool-call", args.call, json.loads(args.args), 50, session)
        print("工具返回正常；业务条数:", content.get("count", "本工具未提供 count"))
    print("原始响应目录:", OUT)


if __name__ == "__main__":
    main()
