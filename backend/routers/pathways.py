"""Toastmasters Pathways tracker endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from services.pathways_data import PATHWAYS
from database import (
    get_pathways_progress, upsert_pathways_project, toggle_project_complete,
)

router = APIRouter()


class ToggleProjectRequest(BaseModel):
    """Request to toggle project completion."""
    completed: bool


@router.get("/")
async def list_paths():
    """List all 11 Toastmasters Pathways with descriptions."""
    paths = []
    for name, data in PATHWAYS.items():
        progress = get_pathways_progress(name)
        completed = sum(1 for p in progress if p.get("completed"))
        total = len(data["projects"])
        paths.append({
            "name": name,
            "description": data["description"],
            "total_projects": total,
            "completed_projects": completed,
            "progress": completed / total if total > 0 else 0,
        })
    return {"paths": paths}


@router.get("/{path_name}")
async def get_path_detail(path_name: str):
    """Get full detail for a specific path with project progress."""
    if path_name not in PATHWAYS:
        raise HTTPException(status_code=404, detail=f"Path '{path_name}' not found")

    path_data = PATHWAYS[path_name]

    # Initialize projects in DB if not present
    existing = get_pathways_progress(path_name)
    if not existing:
        for proj in path_data["projects"]:
            upsert_pathways_project(
                path_name, proj["number"], proj["name"],
                completed=False, completed_date=None,
            )
        existing = get_pathways_progress(path_name)

    # Build response with progress merged
    project_db_map = {p["project_number"]: p for p in existing}
    projects = []
    for proj in path_data["projects"]:
        db_entry = project_db_map.get(proj["number"], {})
        projects.append({
            "number": proj["number"],
            "name": proj["name"],
            "level": proj["level"],
            "objective": proj["objective"],
            "completed": bool(db_entry.get("completed", False)),
            "completed_date": db_entry.get("completed_date"),
        })

    completed_count = sum(1 for p in projects if p["completed"])
    total = len(projects)

    return {
        "name": path_name,
        "description": path_data["description"],
        "total_projects": total,
        "completed_projects": completed_count,
        "progress": completed_count / total if total > 0 else 0,
        "projects": projects,
    }


@router.put("/{path_name}/{project_number}")
async def toggle_project(path_name: str, project_number: int, request: ToggleProjectRequest):
    """Toggle a project's completion status."""
    if path_name not in PATHWAYS:
        raise HTTPException(status_code=404, detail=f"Path '{path_name}' not found")

    # Verify project number exists
    project_numbers = [p["number"] for p in PATHWAYS[path_name]["projects"]]
    if project_number not in project_numbers:
        raise HTTPException(status_code=404, detail=f"Project #{project_number} not found in {path_name}")

    toggle_project_complete(path_name, project_number, request.completed)

    return {
        "path_name": path_name,
        "project_number": project_number,
        "completed": request.completed,
        "message": "Project updated successfully",
    }
