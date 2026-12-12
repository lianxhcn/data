"""真实启动 MCP 子进程，并检查计算、错误处理及三条调用路径的一致性。

本脚本不调用大模型，不测 Agent 推理质量或 token 消耗。
运行: python code/verify_research_demo.py
"""
import asyncio
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from research_core import summarize_dataset

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "root"
EVIDENCE = ROOT / "evidence" / "root"


def decode_result(result) -> dict:
    if result.structuredContent is not None:
        return result.structuredContent
    text = "\n".join(block.text for block in result.content if hasattr(block, "text"))
    return json.loads(text)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    checks = []
    traces = []

    def check(name, passed, detail):
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    parameters = StdioServerParameters(command=sys.executable, args=[str(ROOT / "code" / "research_server.py")])
    with (EVIDENCE / "mcp-stderr.txt").open("w", encoding="utf-8") as error_log:
        async with stdio_client(parameters, errlog=error_log) as (read, write):
            async with ClientSession(read, write) as session:
                initialized = await session.initialize()
                traces.append({"method": "initialize", "result": initialized.model_dump(mode="json")})
                check("initialize", initialized.serverInfo.name == "research-demo", initialized.protocolVersion)
                tools = await session.list_tools()
                traces.append({"method": "tools/list", "result": tools.model_dump(mode="json")})
                check("tool_discovery", [x.name for x in tools.tools] == ["summarize_dataset"], [x.name for x in tools.tools])
                for column, expected_n, expected_mean in [("sales", 5, 18.0), ("cost", 6, 12.5)]:
                    result = await session.call_tool("summarize_dataset", {"dataset_id": "demo-sales", "column": column})
                    traces.append({"method": "tools/call", "column": column, "result": result.model_dump(mode="json")})
                    actual = decode_result(result)
                    # 均值基准来自对教学数值的独立手算，未再调用计算核心求基准。
                    check(f"arithmetic_{column}", not result.isError and actual["n_rows"] == 6 and actual["n_observed"] == expected_n and actual["mean"] == expected_mean and actual["n_missing"] == 6 - expected_n, actual)
                    direct = summarize_dataset("demo-sales", column)
                    cli = subprocess.run([sys.executable, str(ROOT / "code" / "research_core.py"), "--dataset", "demo-sales", "--column", column], text=True, capture_output=True, check=True)
                    cli_result = json.loads(cli.stdout)
                    check(f"path_equivalence_{column}", actual == direct == cli_result, "function == CLI == MCP, including file SHA-256")
                    (OUT / f"summary-{column}.json").write_text(json.dumps(actual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                for label, args in [
                    ("unknown_dataset", {"dataset_id": "../../private.csv", "column": "sales"}),
                    ("unknown_column", {"dataset_id": "demo-sales", "column": "profit"}),
                ]:
                    result = await session.call_tool("summarize_dataset", args)
                    traces.append({"method": "tools/call", "case": label, "result": result.model_dump(mode="json")})
                    check(label, result.isError, "server returned isError=true")
                resources = await session.list_resources()
                check("resource_discovery", any(str(x.uri) == "dataset://demo-sales/dictionary" for x in resources.resources), "dataset dictionary available")
                dictionary = await session.read_resource("dataset://demo-sales/dictionary")
                traces.append({"method": "resources/read", "result": dictionary.model_dump(mode="json")})
                content = json.loads(dictionary.contents[0].text)
                check("resource_read", content["source_type"] == "teaching_constructed", content)
                prompts = await session.list_prompts()
                check("prompt_discovery", any(x.name == "audit_summary" for x in prompts.prompts), "audit_summary available")
                prompt = await session.get_prompt("audit_summary")
                traces.append({"method": "prompts/get", "result": prompt.model_dump(mode="json")})
                check("prompt_read", "input_sha256" in prompt.messages[0].content.text, "prompt retains provenance field")
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "mcp_sdk": version("mcp"),
        "llm_calls": 0,
        "scope": "deterministic_local_stdio_protocol_and_calculation",
        "checks": checks,
        "passed": sum(c["passed"] for c in checks),
        "total": len(checks),
    }
    (OUT / "protocol-checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVIDENCE / "protocol-trace.json").write_text(json.dumps(traces, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "total": report["total"], "mcp_sdk": report["mcp_sdk"], "llm_calls": 0}, ensure_ascii=False))
    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
