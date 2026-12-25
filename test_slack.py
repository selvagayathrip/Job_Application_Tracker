from dotenv import load_dotenv
from api.services.slack_service import send_slack_notification
load_dotenv()
result = send_slack_notification(
    "Hello! Job Application Tracker Slack integration is working."
)
print("Slack notification result:", result)