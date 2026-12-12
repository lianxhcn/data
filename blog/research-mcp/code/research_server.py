"""使用 MCP Python SDK 1.29.0 暴露一个只读教学工具。

本程序没有数据写入工具。此设计限制的是本示例所实现的动作，
不构成对 Python 进程的操作系统沙箱。
"""
import json
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from research_core import summarize_dataset as compute_summary

mcp = FastMCP("research-demo", log_level="WARNING")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False))
def summarize_dataset(dataset_id: str, column: str = "sales") -> dict:
    """审计教学数据 demo-sales 的 sales 或 cost 列，返回缺失数、均值与输入指纹。"""
    return compute_summary(dataset_id, column)


@mcp.resource("dataset://demo-sales/dictionary")
def data_dictionary() -> str:
    """返回教学数据定义。"""
    return json.dumps({
        "dataset_id": "demo-sales",
        "source_type": "teaching_constructed",
        "unit_of_observation": "store-month",
        "store": "虚构商店 A 或 B",
        "month": "月份字符串 YYYY-MM",
        "sales": "销售额，教学单位；空白为缺失值，不能补零",
        "cost": "成本，教学单位",
    }, ensure_ascii=False)


@mcp.prompt()
def audit_summary() -> str:
    """给出汇报审计结果的模板，不代替数据计算。"""
    return "请调用 summarize_dataset，报告样本量、非缺失数、缺失数和均值，注明这是教学构造数据，并保留 input_sha256。"


if __name__ == "__main__":
    # stdio 的标准输出用于协议消息，诊断信息使用 stderr。
    mcp.run(transport="stdio")
