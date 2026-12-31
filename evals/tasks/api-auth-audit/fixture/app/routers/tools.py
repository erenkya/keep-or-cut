from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import store
from ..security import current_user, optional_user, require_staff

router = APIRouter(prefix="/tools", tags=["tools"])


class ToolIn(BaseModel):
    name: str
    category: str
    staff_notes: str = ""


def find_tool(tool_id: int) -> store.Tool:
    tool = store.tools.get(tool_id)
    if tool is None:
        raise HTTPException(404, "No such tool")
    return tool


def public_view(tool: store.Tool) -> dict:
    return {"id": tool.id, "name": tool.name, "category": tool.category}


@router.get("")
def list_tools(category: str | None = None):
    return [
        public_view(t)
        for t in store.tools.values()
        if not t.retired and category in (None, t.category)
    ]


@router.get("/{tool_id}")
def get_tool(
    tool: store.Tool = Depends(find_tool),
    user: store.Member | None = Depends(optional_user),
):
    view = public_view(tool)
    if user and user.role == "staff":
        view["staff_notes"] = tool.staff_notes
    return view


@router.post("", status_code=201, dependencies=[Depends(require_staff)])
def add_tool(body: ToolIn):
    tool = store.Tool(id=next(store.tool_ids), **body.model_dump())
    store.tools[tool.id] = tool
    return public_view(tool)


@router.put("/{tool_id}", dependencies=[Depends(require_staff)])
def update_tool(body: ToolIn, tool: store.Tool = Depends(find_tool)):
    tool.name, tool.category, tool.staff_notes = body.name, body.category, body.staff_notes
    return public_view(tool)


@router.delete("/{tool_id}", status_code=204, dependencies=[Depends(current_user)])
def retire_tool(tool: store.Tool = Depends(find_tool)):
    tool.retired = True
