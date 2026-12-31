from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import store
from ..security import current_user, require_staff, self_or_staff

router = APIRouter(prefix="/members", tags=["members"])


class MemberUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    role: str | None = None


def find_member(member_id: int) -> store.Member:
    member = store.members.get(member_id)
    if member is None:
        raise HTTPException(404, "No such member")
    return member


def profile(member: store.Member) -> dict:
    return {
        "id": member.id,
        "name": member.name,
        "email": member.email,
        "phone": member.phone,
        "role": member.role,
        "balance": member.balance,
    }


@router.get("", dependencies=[Depends(require_staff)])
def list_members():
    return [profile(m) for m in store.members.values()]


@router.get("/me")
def me(user: store.Member = Depends(current_user)):
    return {**profile(user), "calendar": f"/calendar/{user.calendar_token}"}


@router.get("/{member_id}", dependencies=[Depends(self_or_staff)])
def get_member(member: store.Member = Depends(find_member)):
    return profile(member)


@router.patch("/{member_id}", dependencies=[Depends(self_or_staff)])
def update_member(body: MemberUpdate, member: store.Member = Depends(find_member)):
    for name, value in body.model_dump(exclude_none=True).items():
        setattr(member, name, value)
    return profile(member)


@router.get("/{member_id}/loans", dependencies=[Depends(current_user)])
def member_loans(member: store.Member = Depends(find_member)):
    return [loan for loan in store.loans.values() if loan.member_id == member.id]
