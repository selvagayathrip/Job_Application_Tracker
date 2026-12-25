import os
import requests
import logging
logger = logging.getLogger(__name__)
def send_slack_notification(message):
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        logger.error("Slack webhook URL not configured")
        return False
    try:
        response = requests.post(
            webhook_url,
            json={"text": message},
            timeout=2
        )
        response.raise_for_status()
        logger.info("Slack notification sent successfully")
        return True
    except requests.RequestException as e:
        logger.error(f"Slack notification failed: {e}")
        return False
