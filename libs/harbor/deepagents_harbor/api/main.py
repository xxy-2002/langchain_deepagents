from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session

from ..storage import crud
from ..storage.database import get_session, init_db
from ..storage.schemas import HealthResponse, RunCreate, RunRead, WorkflowCreate, WorkflowRead

app = FastAPI(title="DeepAgents Harbor API")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/healthz", response_model=HealthResponse)
def healthcheck() -> HealthResponse:
    return HealthResponse(status="ok")


SessionDep = Annotated[Session, Depends(get_session)]


@app.post("/workflows", response_model=WorkflowRead, status_code=201)
def create_workflow(payload: WorkflowCreate, session: SessionDep) -> WorkflowRead:
    workflow = crud.create_workflow(
        session=session, name=payload.name, definition_json=payload.definition_json
    )
    return WorkflowRead.model_validate(workflow)


@app.get("/workflows/{workflow_id}", response_model=WorkflowRead)
def get_workflow(workflow_id: UUID, session: SessionDep) -> WorkflowRead:
    workflow = crud.get_workflow(session=session, workflow_id=workflow_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowRead.model_validate(workflow)


@app.post("/runs", response_model=RunRead, status_code=201)
def create_run(payload: RunCreate, session: SessionDep) -> RunRead:
    if not crud.workflow_exists(session=session, workflow_id=payload.workflow_id):
        raise HTTPException(status_code=404, detail="Workflow not found")
    run = crud.create_run(
        session=session, workflow_id=payload.workflow_id, input_json=payload.input
    )
    return RunRead.model_validate(run)


@app.get("/runs/{run_id}", response_model=RunRead)
def get_run(run_id: UUID, session: SessionDep) -> RunRead:
    run = crud.get_run(session=session, run_id=run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunRead.model_validate(run)
