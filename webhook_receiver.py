
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from api.services.webhook_service import verify_signature

load_dotenv()

app = Flask(__name__)


@app.route("/webhook", methods=["POST"])
def receive_webhook():
    payload = request.get_json()
    signature = request.headers.get("X-Webhook-Signature", "")

    if not verify_signature(payload, signature):
        return jsonify({
            "error": "Invalid signature"
        }), 401

    print("Webhook received successfully!")
    print("Payload:", payload)

    return jsonify({
        "message": "Webhook received successfully"
    }), 200


if __name__ == "__main__":
    app.run(port=5001, debug=False)
