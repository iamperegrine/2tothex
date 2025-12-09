#!/usr/bin/env python3
"""Single check for GitHub Actions - runs once per invocation."""

import os
import json
import requests

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")
X_BEARER_TOKEN = os.environ.get("X_BEARER_TOKEN")
STATE_FILE = "last_count.json"

def powers_of_2_crossed(old_count, new_count):
    crossed = []
    power = 1
    while power <= new_count:
        if old_count < power <= new_count:
            crossed.append(power)
        power *= 2
    return crossed

def get_follower_count():
    resp = requests.get(
        "https://api.x.com/2/users/by/username/turbopuffer",
        headers={"Authorization": f"Bearer {X_BEARER_TOKEN}"},
        params={"user.fields": "public_metrics"}
    )
    resp.raise_for_status()
    return resp.json()["data"]["public_metrics"]["followers_count"]

def send_slack_notification(milestone, current):
    requests.post(SLACK_WEBHOOK_URL, json={
        "text": f"🎉 @turbopuffer crossed {milestone:,} followers (now at {current:,}) — that's 2^{milestone.bit_length()-1}!"
    })

def load_last_count():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f).get("count", 0)
    return 0

def save_last_count(count):
    with open(STATE_FILE, "w") as f:
        json.dump({"count": count}, f)

if __name__ == "__main__":
    last_count = load_last_count()
    count = get_follower_count()
    print(f"Last: {last_count:,} → Current: {count:,}")
    
    crossed = powers_of_2_crossed(last_count, count)
    for milestone in crossed:
        print(f"🎉 Crossed {milestone:,}! Sending notification...")
        send_slack_notification(milestone, count)
    
    save_last_count(count)
