import hashlib
import hmac
import secrets

from fastapi import Depends, Header, HTTPException

from . import store


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}:{digest.hex()}"


def check_password(password: str, stored: str) -> bool:
    salt, digest = stored.split(":")
    actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
    return hmac.compare_digest(actual.hex(), digest)


def valid_signature(body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def optional_user(authorization: str = Header(default="")) -> store.Member | None:
    member_id = store.sessions.get(authorization.removeprefix("Bearer "))
    return store.members.get(member_id)


def current_user(user: store.Member | None = Depends(optional_user)) -> store.Member:
    if user is None:
        raise HTTPException(401, "Sign in first")
    return user


def require_staff(user: store.Member = Depends(current_user)) -> store.Member:
    if user.role != "staff":
        raise HTTPException(403, "Staff only")
    return user


def self_or_staff(member_id: int, user: store.Member = Depends(current_user)) -> store.Member:
    if user.id != member_id and user.role != "staff":
        raise HTTPException(403, "Not your profile")
    return user


def can_manage_loan(user: store.Member, loan: store.Loan) -> bool:
    return user.role == "staff" or loan.member_id == user.id
