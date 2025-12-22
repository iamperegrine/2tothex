#!/usr/bin/env python3
"""Single check for GitHub Actions - runs once per invocation."""

import os
import requests

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")
X_BEARER_TOKEN = os.environ.get("X_BEARER_TOKEN")
GITHUB_TOKEN = os.environ.get("GH_PAT")
GITHUB_REPOSITORY = os.environ.get("GITHUB_REPOSITORY")
VAR_NAME = "LAST_FOLLOWER_COUNT"

def powers_of_2_crossed(old_count, new_count):
    crossed = []
    power = 1
    while power <= new_count:
        if old_count < power <= new_count:
            crossed.append(power)
        power *= 2
    return crossed

def get_follower_count(last_count):
    try:
        resp = requests.get(
            "https://api.x.com/2/users/by/username/turbopuffer",
            headers={"Authorization": f"Bearer {X_BEARER_TOKEN}"},
            params={"user.fields": "public_metrics"}
        )
        resp.raise_for_status()
        return resp.json()["data"]["public_metrics"]["followers_count"]
    except:
        print("X API rate limited")
        return last_count

def send_slack_notification(milestone, current):
    requests.post(SLACK_WEBHOOK_URL, json={
        "text": f"📈 <https://x.com/turbopuffer|@turbopuffer> has crossed 2^{milestone.bit_length()-1} followers"
    })

def load_last_count():
    """Load last count from GitHub repository variable. Returns None if not set."""
    resp = requests.get(
        f"https://api.github.com/repos/{GITHUB_REPOSITORY}/actions/variables/{VAR_NAME}",
        headers={"Authorization": f"Bearer {GITHUB_TOKEN}"}
    )
    if resp.ok:
        return int(resp.json()["value"])
    return None

def save_last_count(count):
    """Save count to GitHub repository variable (creates if doesn't exist)."""
    url = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/actions/variables/{VAR_NAME}"
    headers = {"Authorization": f"Bearer {GITHUB_TOKEN}"}
    payload = {"name": VAR_NAME, "value": str(count)}
    
    # Try to update first, create if it doesn't exist
    resp = requests.patch(url, headers=headers, json=payload)
    if resp.status_code == 404:
        resp = requests.post(
            f"https://api.github.com/repos/{GITHUB_REPOSITORY}/actions/variables",
            headers=headers,
            json=payload
        )
    
    if not resp.ok:
        print(f"Failed to save count: {resp.status_code} {resp.text}")
    else:
        print(f"Saved count: {count:,}")

if __name__ == "__main__":
    last_count = load_last_count()
    count = get_follower_count(last_count)
    
    if last_count is None:
        # First run - initialize cache without spamming all historical milestones
        print(f"First run, initializing cache with count: {count:,}")
    else:
        print(f"Last: {last_count:,} → Current: {count:,}")
        crossed = powers_of_2_crossed(last_count, count)
        for milestone in crossed:
            print(f"🎉 Crossed {milestone:,}! Sending notification...")
            send_slack_notification(milestone, count)
    
    save_last_count(count)
