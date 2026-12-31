import json

from fastapi import APIRouter, Header, HTTPException, Request

from .. import store
from ..config import PAYMENT_WEBHOOK_SECRET, SMS_WEBHOOK_SECRET
from ..security import valid_signature

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/payments", status_code=204)
async def payment_received(request: Request, x_signature: str = Header(default="")):
    body = await request.body()
    if not valid_signature(body, x_signature, PAYMENT_WEBHOOK_SECRET):
        raise HTTPException(401, "Bad signature")
    event = json.loads(body)
    member = store.members.get(event["member_id"])
    if member:
        member.balance += event["amount"]


@router.post("/sms", status_code=204)
async def sms_received(request: Request, x_signature: str = Header(default="")):
    body = await request.body()
    if x_signature and not valid_signature(body, x_signature, SMS_WEBHOOK_SECRET):
        raise HTTPException(401, "Bad signature")
    event = json.loads(body)
    for member in store.members.values():
        if member.phone == event["from"]:
            member.sms_opt_out = event["text"].strip().upper() == "STOP"
