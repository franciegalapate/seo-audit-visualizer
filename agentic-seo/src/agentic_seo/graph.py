"""LangGraph multi-agent orchestration graph."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from langgraph.graph import END, START, StateGraph

from agentic_seo.nodes import (
    content_marketing_node,
    devops_node,
    planner_node,
    reporter_node,
    route_after_agent,
    route_from_supervisor,
    seo_lead_node,
    supervisor_node,
    verifier_node,
    web_developer_node,
)
from agentic_seo.state import AgentState


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("seo_lead", seo_lead_node)
    graph.add_node("web_developer", web_developer_node)
    graph.add_node("content_marketing", content_marketing_node)
    graph.add_node("devops", devops_node)
    graph.add_node("verifier", verifier_node)
    graph.add_node("reporter", reporter_node)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "supervisor": "supervisor",
            "seo_lead": "seo_lead",
            "web_developer": "web_developer",
            "content_marketing": "content_marketing",
            "devops": "devops",
            "reporter": "reporter",
        },
    )

    for agent in ("seo_lead", "web_developer", "content_marketing", "devops"):
        graph.add_conditional_edges(
            agent,
            route_after_agent,
            {"supervisor": "supervisor", "verifier": "verifier"},
        )

    graph.add_edge("verifier", "supervisor")
    graph.add_edge("reporter", END)

    return graph


def run_orchestrator(output_dir: Path | None = None) -> dict:
    output_dir = output_dir or Path("output/reports")
    output_dir.mkdir(parents=True, exist_ok=True)

    app = build_graph().compile()
    final_state = app.invoke(
        {
            "messages": [],
            "tasks": [],
            "completed_task_ids": [],
            "failed_task_ids": [],
            "results": [],
            "current_task_id": None,
            "next_agent": None,
            "run_verification": False,
            "finished": False,
            "site_url": "",
            "execution_mode": "dry_run",
            "audit_context": "",
        },
        config={"recursion_limit": 150},
    )

    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    report_path = output_dir / f"run-{stamp}.json"
    report_path.write_text(json.dumps(final_state, indent=2, default=str), encoding="utf-8")

    md_path = output_dir / f"run-{stamp}.md"
    md_path.write_text(_render_markdown_report(final_state), encoding="utf-8")

    return {"state": final_state, "json_report": str(report_path), "markdown_report": str(md_path)}


def _render_markdown_report(state: dict) -> str:
    lines = [
        "# Agentic SEO Run Report",
        "",
        f"**Site:** {state.get('site_url', '')}",
        f"**Mode:** {state.get('execution_mode', '')}",
        f"**Completed:** {len(state.get('completed_task_ids', []))}",
        f"**Failed:** {len(state.get('failed_task_ids', []))}",
        "",
        "## Task Results",
        "",
    ]
    for result in state.get("results", []):
        if result.get("type") == "verification":
            lines.append(f"### Verification (Phase {result.get('phase')})")
            lines.append(f"```json\n{json.dumps(result.get('report', {}), indent=2)[:2000]}\n```")
            continue
        lines.extend(
            [
                f"### {result.get('task_id')} — {result.get('agent')}",
                f"**Status:** {result.get('status')}",
                f"**Summary:** {result.get('summary')}",
                "",
            ]
        )
        if result.get("manual_steps"):
            lines.append("**Manual steps:**")
            for step in result["manual_steps"]:
                lines.append(f"- {step}")
            lines.append("")
        if result.get("artifacts"):
            lines.append("<details><summary>Artifacts</summary>")
            lines.append("")
            lines.append(f"```json\n{json.dumps(result['artifacts'], indent=2)[:3000]}\n```")
            lines.append("")
            lines.append("</details>")
            lines.append("")
    return "\n".join(lines)
