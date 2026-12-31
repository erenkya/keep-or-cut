from fastapi import APIRouter

from .. import store
from .members import find_member

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
def stats():
    return {
        "members": len(store.members),
        "tools": sum(not t.retired for t in store.tools.values()),
        "open_loans": sum(not l.returned for l in store.loans.values()),
    }


@router.post("/members/{member_id}/sign-out", status_code=204)
def sign_out_member(member_id: int):
    find_member(member_id)
    for token in [t for t, owner in store.sessions.items() if owner == member_id]:
        del store.sessions[token]


@router.delete("/members/{member_id}", status_code=204)
def delete_member(member_id: int):
    find_member(member_id)
    sign_out_member(member_id)
    for loan_id in [l.id for l in store.loans.values() if l.member_id == member_id]:
        del store.loans[loan_id]
    del store.members[member_id]
