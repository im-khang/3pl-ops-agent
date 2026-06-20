# ruff: noqa
"""3PL Ops Agent — ADK 2.0 Workflow API.

Deterministic local graph workflow:
  START -> parse_question -> query_bigquery -> format_report

No hosted model required for local prototype. BigQuery is represented by a local
Excel/CSV fallback until Khang provides a live BigQuery table/schema.
"""

from typing import Any

from google.genai import types
from google.adk.apps import App
from google.adk.workflow import START, FunctionNode, Workflow

from app.tools import parse_intent, query_3pl_data


def parse_question(node_input: str) -> dict[str, Any]:
    """Parse manager question into intent and filters."""
    return parse_intent(str(node_input))


def query_bigquery(node_input: dict[str, Any]) -> str:
    """Query 3PL operations data via local fallback BigQuery-style tool."""
    intent = node_input.get("intent", "kpi_summary")
    filters = node_input.get("filters", {})
    return query_3pl_data(intent=intent, filters=filters)


def format_report(node_input: str) -> types.Content:
    """Format query result as a concise logistics manager report."""
    table = str(node_input)
    text = (
        "3PL logistics report\n"
        "Source: local fallback dataset `e13_excel_case_on_3pl_performance_management.xlsx`.\n\n"
        f"{table}\n\n"
        "Use this as prototype output; connect BigQuery table/schema later for live ops data."
    )
    return types.Content(role="model", parts=[types.Part(text=text)])


parse_node = FunctionNode(func=parse_question, name="parse_question")
query_node = FunctionNode(func=query_bigquery, name="query_bigquery")
report_node = FunctionNode(func=format_report, name="format_report")

root_agent = Workflow(
    name="root_agent",
    description="3PL logistics reporting workflow: parse question, query data, format report.",
    edges=[(START, parse_node, query_node, report_node)],
)

app = App(root_agent=root_agent, name="app")
