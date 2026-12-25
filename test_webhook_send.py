from dotenv import load_dotenv
from api.services.webhook_service import send_webhook

load_dotenv()

payload = {
    "event": "application.status_changed",
    "company": "Infosys",
    "role": "Python Developer",
    "status": "OFFER"
}

result = send_webhook(
    "http://127.0.0.1:5001/webhook",
    payload
)

print("Final result:", result)