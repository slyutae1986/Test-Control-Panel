from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.interfaces.http.dependencies import get_engine, get_settings
from app.infrastructure.db.repositories import SqlExecutionRepository

router = APIRouter()


def _b64url_encode(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


def _b64url_decode(text: str) -> str:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding).decode()


def _artifact_dir(execution_id: str) -> Path:
    s = get_settings()
    return Path(s.artifact_root) / execution_id


@router.get("/executions/{execution_id}/artifacts", response_model=list[dict])
def list_artifacts(execution_id: str) -> list[dict]:
    repo = SqlExecutionRepository(get_engine())
    if repo.get(execution_id) is None:
        raise HTTPException(status_code=404, detail="Execution not found")

    base = _artifact_dir(execution_id)
    if not base.exists():
        return []

    items = []
    for p in sorted(base.iterdir()):
        if not p.is_file():
            continue
        items.append(
            {
                "artifact_id": _b64url_encode(p.name),
                "filename": p.name,
                "size_bytes": p.stat().st_size,
            }
        )
    return items


@router.get("/executions/{execution_id}/artifacts/{artifact_id}/download")
def download_artifact(execution_id: str, artifact_id: str):
    repo = SqlExecutionRepository(get_engine())
    if repo.get(execution_id) is None:
        raise HTTPException(status_code=404, detail="Execution not found")

    base = _artifact_dir(execution_id).resolve()
    try:
        filename = _b64url_decode(artifact_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Invalid artifact id")

    file_path = (base / filename).resolve()

    # 防止 path traversal
    if base not in file_path.parents:
        raise HTTPException(status_code=400, detail="Invalid artifact id")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Artifact not found")

    content_type, _ = mimetypes.guess_type(str(file_path))
    return FileResponse(
        path=str(file_path),
        media_type=content_type or "application/octet-stream",
        filename=file_path.name,
    )
