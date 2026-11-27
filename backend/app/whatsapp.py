
import os
import hmac
import hashlib
from fastapi.responses import PlainTextResponse

from fastapi import APIRouter, Request, HTTPException, Query

router = APIRouter(prefix="/api/whatsapp", tags=["WhatsApp"])

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")
APP_SECRET = os.getenv("META_APP_SECRET")


# 1. Verify webhook with Meta
@router.get("/webhook")
def verify_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and token == VERIFY_TOKEN
    ):
        return PlainTextResponse(content=challenge)

    raise HTTPException(
        status_code=403,
        detail="Webhook verification failed"
    )


# 2. Receive WhatsApp webhook events
@router.post("/webhook")
async def receive_webhook(request: Request):

    if not APP_SECRET:
        raise HTTPException(
            status_code=503,
            detail="WhatsApp App Secret is not configured"
        )

    body = await request.body()

    signature = request.headers.get(
        "X-Hub-Signature-256"
    )

    if not signature:
        raise HTTPException(
            status_code=401,
            detail="Missing webhook signature"
        )

    expected_signature = "sha256=" + hmac.new(
        APP_SECRET.encode("utf-8"),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        signature,
        expected_signature
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    print("WhatsApp webhook event received")

    return {
        "status": "received"
    }
