"""
Google Analytics 4 (GA4) Synthetic Events Generator

This script generates and sends synthetic campaign engagement events to GA4
using the Measurement Protocol API. Useful for testing and data simulation.

Requirements:
    - GA4 Measurement ID
    - GA4 API Secret
    - requests library

Usage:
    Set environment variables:
        export GA4_MEASUREMENT_ID='your-measurement-id'
        export GA4_API_SECRET='your-api-secret'
    
    Then run:
        python ga4_synthetic_events.py
"""

import requests
import random
import time
import os
import sys
from typing import List


def send_ga4_event(measurement_id: str, api_secret: str, campaign_id: str) -> bool:
    """
    Send a synthetic campaign engagement event to GA4.
    
    Args:
        measurement_id (str): GA4 Measurement ID
        api_secret (str): GA4 API Secret
        campaign_id (str): Campaign ID to associate with the event
    
    Returns:
        bool: True if successful, False otherwise
    """
    url = f'https://www.google-analytics.com/mp/collect?measurement_id={measurement_id}&api_secret={api_secret}'
    
    payload = {
        "client_id": f"{random.randint(100000, 999999)}.{random.randint(100000, 999999)}",
        "events": [
            {
                "name": "campaign_engagement",
                "params": {
                    "campaign_id": campaign_id,
                    "page_views": random.randint(800, 2000),
                    "session_duration": random.randint(100, 300),
                    "bounce_rate": round(random.uniform(0.2, 0.5), 2),
                    "conversion_events": random.randint(5, 40)
                }
            }
        ]
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print(f"✓ Sent event for {campaign_id}: Status {response.status_code}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Failed to send event for {campaign_id}: {e}")
        return False


def main():
    """Main execution function."""
    # Get credentials from environment variables
    measurement_id = os.getenv('GA4_MEASUREMENT_ID')
    api_secret = os.getenv('GA4_API_SECRET')
    
    if not measurement_id or not api_secret:
        print("Error: Missing required environment variables")
        print("Please set GA4_MEASUREMENT_ID and GA4_API_SECRET")
        print("\nExample:")
        print("  export GA4_MEASUREMENT_ID='G-XXXXXXXXXX'")
        print("  export GA4_API_SECRET='your-api-secret'")
        sys.exit(1)
    
    # Campaign IDs matching Salesforce campaigns
    campaign_ids: List[str] = [
        'C_PPC_001', 'C_SOC_002', 'C_DIS_003', 'C_PPC_004', 'C_SOC_005',
        'C_DIS_006', 'C_PPC_007', 'C_SOC_008', 'C_DIS_009', 'C_PPC_010'
    ]
    
    print("="*60)
    print("GA4 Synthetic Events Generator")
    print("="*60)
    print(f"Sending events for {len(campaign_ids)} campaigns...\n")
    
    success_count = 0
    for campaign_id in campaign_ids:
        if send_ga4_event(measurement_id, api_secret, campaign_id):
            success_count += 1
        time.sleep(0.5)  # Small delay to avoid rate limits
    
    print(f"\n{'='*60}")
    print(f"Completed: {success_count}/{len(campaign_ids)} events sent successfully")
    print("="*60)


if __name__ == "__main__":
    main()

