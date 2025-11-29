"""
Amplitude Events Import Script

This script imports campaign engagement events from a CSV file to Amplitude
using the HTTP API. Events are batch uploaded with proper timestamp formatting.

Requirements:
    - Amplitude API Key
    - CSV file with campaign events (amplitude_events_campaign_id.csv)
    - requests library

Usage:
    Set environment variable:
        export AMPLITUDE_API_KEY='your-api-key'
    
    Then run:
        python amplitude_import_campaign_id.py
"""

import csv
import requests
import os
import sys
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path


def parse_date(date_str: str) -> datetime:
    """
    Parse date string in multiple formats.
    
    Args:
        date_str (str): Date string to parse
    
    Returns:
        datetime: Parsed datetime object
    
    Raises:
        ValueError: If date format is not recognized
    """
    date_str = date_str.strip()
    for fmt in ('%Y-%m-%d', '%m/%d/%Y'):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Date format not recognized: {date_str}")


def load_amplitude_events(csv_file: str) -> List[Dict[str, Any]]:
    """
    Load and format events from CSV file for Amplitude API.
    
    Args:
        csv_file (str): Path to CSV file containing events
    
    Returns:
        List[Dict]: List of formatted event dictionaries
    """
    events = []
    
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"CSV file not found: {csv_file}")
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            try:
                # Convert date to Unix timestamp in milliseconds
                dt = parse_date(row['date'])
                timestamp = int(dt.timestamp() * 1000)
                
                event = {
                    "user_id": row['campaign_id'],
                    "event_type": row['event_type'],
                    "event_properties": {
                        "page_views": int(row['page_views']),
                        "session_duration": int(row['session_duration']),
                        "bounce_rate": float(row['bounce_rate']),
                        "conversion_events": int(row['conversion_events'])
                    },
                    "time": timestamp
                }
                events.append(event)
            except (ValueError, KeyError) as e:
                print(f"Warning: Skipping row {row_num}: {e}")
                continue
    
    return events


def upload_to_amplitude(api_key: str, events: List[Dict[str, Any]]) -> bool:
    """
    Upload events to Amplitude using batch API.
    
    Args:
        api_key (str): Amplitude API key
        events (List[Dict]): List of events to upload
    
    Returns:
        bool: True if successful, False otherwise
    """
    url = 'https://api2.amplitude.com/2/httpapi'
    
    payload = {
        "api_key": api_key,
        "events": events
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error uploading to Amplitude: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return False


def main():
    """Main execution function."""
    # Get API key from environment variable
    api_key = os.getenv('AMPLITUDE_API_KEY')
    
    if not api_key:
        print("Error: Missing required environment variable")
        print("Please set AMPLITUDE_API_KEY")
        print("\nExample:")
        print("  export AMPLITUDE_API_KEY='your-api-key'")
        sys.exit(1)
    
    # Get CSV file path
    base_path = Path(__file__).parent.parent  # Go up to project root
    input_data_dir = base_path / 'Input Data'
    csv_file = input_data_dir / 'amplitude_events_campaign_id.csv'
    
    print("="*60)
    print("Amplitude Events Import")
    print("="*60)
    print(f"Loading events from: {csv_file}\n")
    
    try:
        # Load events from CSV
        events = load_amplitude_events(str(csv_file))
        print(f"Loaded {len(events)} events")
        
        if not events:
            print("No events to upload")
            return
        
        # Upload to Amplitude
        print(f"\nUploading {len(events)} events to Amplitude...")
        if upload_to_amplitude(api_key, events):
            print("✓ Successfully uploaded events to Amplitude")
        else:
            print("✗ Failed to upload events")
            sys.exit(1)
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("Import complete")
    print("="*60)


if __name__ == "__main__":
    main()

