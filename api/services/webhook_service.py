import hmac
import hashlib
import json
import os
import requests
import time


def generate_signature(payload):
    secret = os.getenv("WEBHOOK_SECRET")

    if not secret:
        raise ValueError("WEBHOOK_SECRET not configured")

    message = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True
    ).encode("utf-8")

    return hmac.new(
        secret.encode("utf-8"),
        message,
        hashlib.sha256
    ).hexdigest()


def verify_signature(payload, signature):
    expected = generate_signature(payload)

    return hmac.compare_digest(
        expected,
        signature
    )


def send_webhook(url, payload):
    signature = generate_signature(payload)

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": signature
    }

    for attempt in range(1, 4):
        try:
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=5
            )

            response.raise_for_status()
            print(f"Webhook delivered successfully on attempt {attempt}")
            return True

        except requests.RequestException as error:
            print(f"Webhook attempt {attempt} failed: {error}")

            if attempt < 3:
                time.sleep(2)

    print("Webhook delivery failed after 3 attempts")
    return False