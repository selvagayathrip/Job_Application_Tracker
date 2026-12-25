
from dotenv import load_dotenv
from api.services.webhook_service import (
    generate_signature,
    verify_signature
)

load_dotenv()

payload = {
    "company": "Infosys",
    "role": "Python Developer",
    "status": "OFFER"
}

signature = generate_signature(payload)

print("Generated Signature:", signature)

result = verify_signature(payload, signature)

print("Valid Signature:", result)

invalid_result = verify_signature(
    payload,
    "wrong_signature"
)

print("Invalid Signature:", invalid_result)
