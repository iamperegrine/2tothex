#!/usr/bin/env python3
"""Single check for GitHub Actions - runs once per invocation."""

import os
import json
import requests
from playwright.sync_api import sync_playwright

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")
STATE_FILE = "last_count.json"

def powers_of_2_crossed(old_count, new_count):
    """Return list of powers of 2 crossed between old and new count."""
    crossed = []
    power = 1
    while power <= new_count:
        if old_count < power <= new_count:
            crossed.append(power)
        power *= 2
    return crossed

def get_follower_count():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto("https://x.com/turbopuffer", wait_until="networkidle", timeout=60000)
        page.wait_for_selector('a[href="/turbopuffer/verified_followers"]', timeout=30000)
        
        element = page.query_selector('a[href="/turbopuffer/verified_followers"]')
        text = element.inner_text()
        count = int(text.split()[0].replace(",", ""))
        
        browser.close()
        return count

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
