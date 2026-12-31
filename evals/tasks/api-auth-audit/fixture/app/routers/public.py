import hmac

from fastapi import APIRouter, HTTPException

from .. import store

router = APIRouter(tags=["public"])


@router.get("/opening-hours")
def opening_hours():
    return {"tuesday": "17:00-20:00", "saturday": "10:00-14:00"}


@router.get("/calendar/{token}")
def calendar(token: str):
    for member in store.members.values():
        if hmac.compare_digest(member.calendar_token.encode(), token.encode()):
            return [
                {"tool": store.tools[l.tool_id].name, "due": l.due}
                for l in store.loans.values()
                if l.member_id == member.id and not l.returned
            ]
    raise HTTPException(404, "No such calendar")
