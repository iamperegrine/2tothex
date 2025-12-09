#!/usr/bin/env python3
"""
Simple script to monitor @turbopuffer follower count and notify on powers of 2.
"""

import time
import requests
from playwright.sync_api import sync_playwright

SLACK_WEBHOOK_URL = "YOUR_SLACK_WEBHOOK_URL_HERE"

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
        page = browser.new_page()
        page.goto("https://x.com/turbopuffer")
        page.wait_for_selector('a[href="/turbopuffer/verified_followers"]', timeout=15000)
        
        element = page.query_selector('a[href="/turbopuffer/verified_followers"]')
        text = element.inner_text()
        count = int(text.split()[0].replace(",", ""))
        
        browser.close()
        return count

def send_slack_notification(milestone):
    requests.post(SLACK_WEBHOOK_URL, json={
        "text": f"@turbopuffer crossed {milestone:,} followers on X"
    })

def main():
    last_count = 0
    
    while True:
        try:
            count = get_follower_count()
            print(f"Last: {last_count:,} → Current: {count:,}")
            
            crossed = powers_of_2_crossed(last_count, count)
            for milestone in crossed:
                print(f"🎉 Crossed {milestone:,}! Sending notification...")
                send_slack_notification(milestone)
            
            last_count = count
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(60)

if __name__ == "__main__":
    main()
