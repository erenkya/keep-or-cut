from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import store
from ..security import can_manage_loan, current_user

router = APIRouter(prefix="/loans", tags=["loans"], dependencies=[Depends(current_user)])


class LoanIn(BaseModel):
    tool_id: int


class Extension(BaseModel):
    member_id: int
    days: int = 7


def find_loan(loan_id: int) -> store.Loan:
    loan = store.loans.get(loan_id)
    if loan is None:
        raise HTTPException(404, "No such loan")
    return loan


def own_loan(
    loan: store.Loan = Depends(find_loan),
    user: store.Member = Depends(current_user),
) -> store.Loan:
    if loan.member_id != user.id:
        raise HTTPException(404, "No such loan")
    return loan


@router.get("")
def my_loans(user: store.Member = Depends(current_user)):
    return [loan for loan in store.loans.values() if loan.member_id == user.id]


@router.post("", status_code=201)
def borrow(body: LoanIn, user: store.Member = Depends(current_user)):
    tool = store.tools.get(body.tool_id)
    if tool is None or tool.retired:
        raise HTTPException(404, "No such tool")
    if any(l.tool_id == tool.id and not l.returned for l in store.loans.values()):
        raise HTTPException(409, "Already on loan")
    loan = store.Loan(id=next(store.loan_ids), tool_id=tool.id, member_id=user.id)
    store.loans[loan.id] = loan
    return loan


@router.get("/{loan_id}")
def get_loan(loan: store.Loan = Depends(find_loan)):
    borrower = store.members[loan.member_id]
    return {
        "id": loan.id,
        "tool": store.tools[loan.tool_id].name,
        "due": loan.due,
        "returned": loan.returned,
        "borrower": {"name": borrower.name, "phone": borrower.phone},
    }


@router.post("/{loan_id}/return")
def return_tool(loan: store.Loan = Depends(own_loan)):
    loan.returned = True
    return loan


@router.post("/{loan_id}/extend")
def extend(body: Extension, loan: store.Loan = Depends(find_loan)):
    if loan.member_id != body.member_id:
        raise HTTPException(403, "Not your loan")
    if not 1 <= body.days <= 14:
        raise HTTPException(422, "Between 1 and 14 days")
    loan.due += timedelta(days=body.days)
    return loan


@router.delete("/{loan_id}", status_code=204)
def cancel(
    loan: store.Loan = Depends(find_loan),
    user: store.Member = Depends(current_user),
):
    can_manage_loan(user, loan)
    del store.loans[loan.id]
