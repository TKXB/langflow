
from __future__ import annotations
import httpx
from typing import Any
from langflow.custom.custom_component.custom_component import CustomComponent


class LayoutWriterComponent(CustomComponent):
    display_name = "Threatflow: Layout Writer"
    description = "Write layout into OTM.extensions.x-threatflow.layout via Threatflow backend"
    field_config = {
        "baseUrl": {"display_name": "Base URL", "type": "str", "value": "http://127.0.0.1:8889"},
        "otm": {"display_name": "OTM JSON", "type": "dict", "value": {}},
        "op": {"display_name": "Operation", "type": "dict", "value": {"action": "set", "layout": {}}},
    }

    def build(self, baseUrl: str, otm: dict, op: dict) -> dict:
        with httpx.Client(timeout=30) as client:
            r = client.post(f"{baseUrl}/components/LayoutWriter/execute", json={"otm": otm, "op": op})
            r.raise_for_status()
            return r.json()
