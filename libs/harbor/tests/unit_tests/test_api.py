from __future__ import annotations

import importlib
import os
from pathlib import Path

from fastapi.testclient import TestClient


def build_test_client(db_path: Path) -> TestClient:
    os.environ["HARBOR_DB_URL"] = f"sqlite:///{db_path}"

    from deepagents_harbor.storage import database

    importlib.reload(database)

    from deepagents_harbor.api import main

    importlib.reload(main)

    return TestClient(main.app)


def test_workflow_and_run_lifecycle(tmp_path: Path) -> None:
    client = build_test_client(tmp_path / "test.db")

    with client:
        health = client.get("/healthz")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}

        workflow_resp = client.post(
            "/workflows",
            json={"name": "sample", "definition_json": {"steps": ["one"]}},
        )
        assert workflow_resp.status_code == 201
        workflow = workflow_resp.json()
        workflow_id = workflow["id"]
        assert workflow["name"] == "sample"
        assert workflow["definition_json"] == {"steps": ["one"]}

        fetched_workflow = client.get(f"/workflows/{workflow_id}")
        assert fetched_workflow.status_code == 200
        assert fetched_workflow.json()["id"] == workflow_id

        run_resp = client.post(
            "/runs",
            json={"workflow_id": workflow_id, "input": {"payload": True}},
        )
        assert run_resp.status_code == 201
        run = run_resp.json()
        run_id = run["id"]
        assert run["status"] == "queued"
        assert run["input_json"] == {"payload": True}

        fetched_run = client.get(f"/runs/{run_id}")
        assert fetched_run.status_code == 200
        assert fetched_run.json()["workflow_id"] == workflow_id
