from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from langflow.services.deps import get_settings_service
from langflow.interface.components import get_and_cache_all_types_dict, component_cache


router = APIRouter(prefix="/custom-components", tags=["custom-components"])


class CreateCustomComponentRequest(BaseModel):
    name: str = Field(..., description="Component filename without .py")
    component_type: str = Field("custom_components", description="Component type directory")
    code: str = Field(..., description="Python source code for the component")


@router.get("")
async def list_custom_components() -> dict[str, Any]:
    settings = get_settings_service().settings
    return {"components_path": settings.components_path}


@router.post("")
async def create_custom_component(req: CreateCustomComponentRequest) -> dict[str, Any]:
    settings_service = get_settings_service()
    settings = settings_service.settings

    # Resolve target directory
    base_dir = os.environ.get("CUSTOM_COMPONENTS_DIR")
    if not base_dir:
        # default to a user_components directory under langflow's base package
        base_dir = str(Path(__file__).resolve().parents[2] / "custom" / "user_components")

    target_dir = Path(base_dir) / req.component_type
    target_dir.mkdir(parents=True, exist_ok=True)

    # Write file
    filename = f"{req.name}.py"
    target_file = target_dir / filename
    if target_file.exists():
        # Overwrite to allow updates
        target_file.unlink()
    target_file.write_text(req.code, encoding="utf-8")

    # Ensure components_path includes our base_dir
    if base_dir not in settings.components_path:
        settings.components_path.append(base_dir)

    # Invalidate and rebuild cache so UI can see new component immediately
    component_cache.all_types_dict = None
    component_cache.fully_loaded_components.clear()
    await get_and_cache_all_types_dict(settings_service)

    return {"ok": True, "path": str(target_file), "components_path": settings.components_path}

