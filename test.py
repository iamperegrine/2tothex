#!/usr/bin/env python3
"""Test script - always sends a notification."""

import os
import requests

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")
X_BEARER_TOKEN = os.environ.get("X_BEARER_TOKEN")

def get_follower_count():
    resp = requests.get(
        "https://api.x.com/2/users/by/username/turbopuffer",
        headers={"Authorization": f"Bearer {X_BEARER_TOKEN}"},
        params={"user.fields": "public_metrics"}
    )
    resp.raise_for_status()
    return resp.json()["data"]["public_metrics"]["followers_count"]

def send_slack_notification(count):
    resp = requests.post(SLACK_WEBHOOK_URL, json={
        "text": f"[TEST] @turbopuffer currently has {count:,} followers on X"
    })
    print(f"Slack response: {resp.status_code} {resp.text}")

if __name__ == "__main__":
    print(f"Webhook URL: {SLACK_WEBHOOK_URL[:50]}..." if SLACK_WEBHOOK_URL else "Webhook URL: NOT SET")
    count = get_follower_count()
    print(f"Current: {count:,}")
    print("Sending test notification...")
    send_slack_notification(count)
    print("Done!")
