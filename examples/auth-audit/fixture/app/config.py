import os
import secrets

PAYMENT_WEBHOOK_SECRET = os.environ.get("PAYMENT_WEBHOOK_SECRET") or secrets.token_hex(32)
SMS_WEBHOOK_SECRET = os.environ.get("SMS_WEBHOOK_SECRET") or secrets.token_hex(32)
