from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class WorkflowCreate(BaseModel):
    name: str
    definition_json: dict = Field(default_factory=dict)


class WorkflowRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    definition_json: dict
    created_at: datetime
    updated_at: datetime


class RunCreate(BaseModel):
    workflow_id: UUID
    input: dict = Field(default_factory=dict, alias="input")

    class Config:
        populate_by_name = True


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workflow_id: UUID
    status: str
    input_json: dict
    output_json: Optional[dict]
    error: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    finished_at: Optional[datetime]


class HealthResponse(BaseModel):
    status: str
