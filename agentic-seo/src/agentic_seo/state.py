from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field


TaskStatus = Literal["pending", "in_progress", "completed", "failed", "skipped", "needs_human"]
TaskOwner = Literal["SEO Lead", "Web Developer", "Content Marketing", "DevOps / Hosting"]


class Task(BaseModel):
    id: str
    priority: str
    action: str
    findings: list[str] = Field(default_factory=list)
    owner: TaskOwner
    effort: str = ""
    task_type: str = ""
    phase: int
    status: TaskStatus = "pending"
    result: dict | None = None


class TaskResult(BaseModel):
    task_id: str
    agent: str
    status: TaskStatus
    summary: str
    artifacts: dict = Field(default_factory=dict)
    verification: dict | None = None
    manual_steps: list[str] = Field(default_factory=list)


class AgentState(TypedDict):
    site_url: str
    execution_mode: Literal["dry_run", "apply"]
    audit_context: str
    tasks: list[dict]
    current_task_id: str | None
    completed_task_ids: list[str]
    failed_task_ids: list[str]
    results: list[dict]
    messages: Annotated[list, add_messages]
    next_agent: str | None
    run_verification: bool
    finished: bool


OWNER_TO_AGENT: dict[str, str] = {
    "SEO Lead": "seo_lead",
    "Web Developer": "web_developer",
    "Content Marketing": "content_marketing",
    "DevOps / Hosting": "devops",
}

AGENT_TO_OWNER: dict[str, TaskOwner] = {v: k for k, v in OWNER_TO_AGENT.items()}
