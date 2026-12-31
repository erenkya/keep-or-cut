import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import store
from ..mail import send_reset_mail
from ..security import check_password, current_user, hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


class Register(BaseModel):
    name: str
    email: str
    phone: str
    password: str


class Login(BaseModel):
    email: str
    password: str


class ResetRequest(BaseModel):
    email: str


class ResetConfirm(BaseModel):
    token: str
    password: str


@router.post("/register", status_code=201)
def register(body: Register):
    if any(m.email == body.email for m in store.members.values()):
        raise HTTPException(409, "Email already registered")
    member = store.Member(
        id=next(store.member_ids),
        name=body.name,
        email=body.email,
        phone=body.phone,
        password_hash=hash_password(body.password),
        calendar_token=secrets.token_urlsafe(32),
    )
    store.members[member.id] = member
    return {"id": member.id}


@router.post("/login")
def login(body: Login):
    for member in store.members.values():
        if member.email == body.email and check_password(body.password, member.password_hash):
            token = secrets.token_urlsafe(32)
            store.sessions[token] = member.id
            return {"token": token}
    raise HTTPException(401, "Wrong email or password")


@router.post("/logout", status_code=204)
def logout(user: store.Member = Depends(current_user)):
    for token in [t for t, member_id in store.sessions.items() if member_id == user.id]:
        del store.sessions[token]


@router.post("/password-reset", status_code=202)
def request_password_reset(body: ResetRequest):
    for member in store.members.values():
        if member.email == body.email:
            token = secrets.token_urlsafe(32)
            store.reset_tokens[token] = member.id
            send_reset_mail(member.email, token)
    return {"detail": "If the address is registered, a mail is on its way"}


@router.post("/password-reset/confirm", status_code=204)
def confirm_password_reset(body: ResetConfirm):
    member_id = store.reset_tokens.pop(body.token, None)
    if member_id is None:
        raise HTTPException(400, "Invalid or used token")
    store.members[member_id].password_hash = hash_password(body.password)
