from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlmodel import Session, select

from .models import Run, Workflow


def create_workflow(session: Session, name: str, definition_json: dict) -> Workflow:
    workflow = Workflow(name=name, definition_json=definition_json)
    session.add(workflow)
    session.commit()
    session.refresh(workflow)
    return workflow


def get_workflow(session: Session, workflow_id: UUID) -> Optional[Workflow]:
    return session.get(Workflow, workflow_id)


def create_run(session: Session, workflow_id: UUID, input_json: dict) -> Run:
    run = Run(workflow_id=workflow_id, status="queued", input_json=input_json)
    session.add(run)
    session.commit()
    session.refresh(run)
    return run


def get_run(session: Session, run_id: UUID) -> Optional[Run]:
    return session.get(Run, run_id)


def workflow_exists(session: Session, workflow_id: UUID) -> bool:
    statement = select(Workflow.id).where(Workflow.id == workflow_id)
    return session.exec(statement).first() is not None
