from datetime import date

from fastapi import APIRouter

from .. import store

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/overdue")
def overdue():
    rows = []
    for loan in store.loans.values():
        if not loan.returned and loan.due < date.today():
            member = store.members[loan.member_id]
            rows.append({"loan": loan.id, "due": loan.due, "name": member.name, "email": member.email})
    return rows
