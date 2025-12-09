#!/usr/bin/env python3
"""Test script - always sends a notification."""

import os
import requests
from playwright.sync_api import sync_playwright

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL")

def get_follower_count():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://x.com/turbopuffer")
        page.wait_for_selector('a[href="/turbopuffer/verified_followers"]', timeout=15000)
        
        element = page.query_selector('a[href="/turbopuffer/verified_followers"]')
        text = element.inner_text()
        count = int(text.split()[0].replace(",", ""))
        
        browser.close()
        return count

def send_slack_notification(count):
    requests.post(SLACK_WEBHOOK_URL, json={
        "text": f"[TEST] @turbopuffer currently has {count:,} followers on X"
    })

if __name__ == "__main__":
    count = get_follower_count()
    print(f"Current: {count:,}")
    print("Sending test notification...")
    send_slack_notification(count)
    print("Done!")

