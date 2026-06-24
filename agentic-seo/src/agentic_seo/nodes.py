"""LangGraph node implementations."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from agentic_seo.action_plan import load_audit_context, parse_action_plan
from agentic_seo.agents.handlers import (
    run_content_marketing,
    run_devops,
    run_seo_lead,
    run_web_developer,
)
from agentic_seo.config import get_settings
from agentic_seo.state import OWNER_TO_AGENT, AgentState, Task
from agentic_seo.tools.seo_verify import SEOVerifier


AGENT_RUNNERS = {
    "seo_lead": run_seo_lead,
    "web_developer": run_web_developer,
    "content_marketing": run_content_marketing,
    "devops": run_devops,
}


def planner_node(state: AgentState) -> dict:
    settings = get_settings()
    tasks = parse_action_plan(settings.action_plan_path, settings.phase)
    audit = load_audit_context(settings.audit_report_path)
    return {
        "site_url": settings.site_url,
        "execution_mode": settings.execution_mode,
        "audit_context": audit,
        "tasks": [t.model_dump() for t in tasks],
        "current_task_id": None,
        "completed_task_ids": [],
        "failed_task_ids": [],
        "results": [],
        "next_agent": "supervisor",
        "run_verification": False,
        "finished": False,
        "messages": [
            AIMessage(content=f"Loaded {len(tasks)} tasks from {settings.action_plan_path} (mode={settings.execution_mode})")
        ],
    }


def _pending_tasks(state: AgentState) -> list[dict]:
    done = set(state.get("completed_task_ids", []) + state.get("failed_task_ids", []))
    return [t for t in state["tasks"] if t["id"] not in done and t.get("status", "pending") != "skipped"]


def supervisor_node(state: AgentState) -> dict:
    pending = _pending_tasks(state)
    if not pending:
        return {
            "next_agent": "reporter",
            "current_task_id": None,
            "messages": [AIMessage(content="All tasks processed — generating report")],
        }

    task_dict = pending[0]
    owner = task_dict["owner"]
    agent = OWNER_TO_AGENT.get(owner, "seo_lead")
    return {
        "current_task_id": task_dict["id"],
        "next_agent": agent,
        "messages": [AIMessage(content=f"Routing [{task_dict['priority']}] {task_dict['action'][:60]}... → {agent}")],
    }


def _get_current_task(state: AgentState) -> Task:
    task_id = state["current_task_id"]
    for t in state["tasks"]:
        if t["id"] == task_id:
            return Task(**t)
    raise ValueError(f"Task not found: {task_id}")


def _agent_node(state: AgentState, agent_name: str) -> dict:
    task = _get_current_task(state)
    runner = AGENT_RUNNERS[agent_name]
    result = runner(task, state.get("audit_context", ""))

    completed = list(state.get("completed_task_ids", []))
    failed = list(state.get("failed_task_ids", []))
    results = list(state.get("results", []))
    tasks = [dict(t) for t in state["tasks"]]

    for i, t in enumerate(tasks):
        if t["id"] == task.id:
            tasks[i]["status"] = result.status
            tasks[i]["result"] = result.model_dump()
            break

    if result.status in ("completed", "needs_human"):
        completed.append(task.id)
    else:
        failed.append(task.id)

    results.append(result.model_dump())
    return {
        "tasks": tasks,
        "completed_task_ids": completed,
        "failed_task_ids": failed,
        "results": results,
        "next_agent": "supervisor",
        "run_verification": task.phase == 1 and result.status == "completed",
        "messages": [AIMessage(content=f"[{agent_name}] {result.summary}")],
    }


def seo_lead_node(state: AgentState) -> dict:
    return _agent_node(state, "seo_lead")


def web_developer_node(state: AgentState) -> dict:
    return _agent_node(state, "web_developer")


def content_marketing_node(state: AgentState) -> dict:
    return _agent_node(state, "content_marketing")


def devops_node(state: AgentState) -> dict:
    return _agent_node(state, "devops")


def verifier_node(state: AgentState) -> dict:
    settings = get_settings()
    verifier = SEOVerifier(settings)
    report = verifier.phase1_checks()
    passed = report["checks"].get("passed", False)
    return {
        "run_verification": False,
        "next_agent": "supervisor",
        "messages": [
            AIMessage(content=f"Phase 1 verification: {'PASSED' if passed else 'FAILED'} — {report['checks']}")
        ],
        "results": list(state.get("results", []))
        + [{"type": "verification", "phase": 1, "report": report}],
    }


def reporter_node(state: AgentState) -> dict:
    completed = len(state.get("completed_task_ids", []))
    failed = len(state.get("failed_task_ids", []))
    needs_human = sum(1 for r in state.get("results", []) if r.get("status") == "needs_human")
    summary = (
        f"Run complete: {completed} completed, {failed} failed, {needs_human} need manual steps. "
        f"See output/reports/ for artifacts."
    )
    return {
        "finished": True,
        "next_agent": None,
        "messages": [AIMessage(content=summary)],
    }


def route_from_supervisor(state: AgentState) -> str:
    nxt = state.get("next_agent") or "reporter"
    if nxt == "supervisor":
        return "supervisor"
    return nxt


def route_after_agent(state: AgentState) -> str:
    if state.get("run_verification"):
        return "verifier"
    return "supervisor"
