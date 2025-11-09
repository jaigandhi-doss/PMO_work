#!/usr/bin/env python3
import os
import sys
import requests
import json

API_URL = "https://api.fireflies.ai/graphql"
TOKEN = os.getenv("FIREFLIES_TOKEN")

if not TOKEN:
    print("Error: FIREFLIES_TOKEN not set")
    sys.exit(1)

meeting_id = sys.argv[1] if len(sys.argv) > 1 else None
if not meeting_id:
    print("Usage: python test_fireflies_api.py <meeting_id>")
    sys.exit(1)

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

# Test 1: Minimal query
print("Test 1: Minimal query (just id and title)")
query1 = """
query Transcript($transcriptId: String!) {
  transcript(id: $transcriptId) {
    id
    title
  }
}
"""
variables1 = {"transcriptId": meeting_id}
resp1 = requests.post(API_URL, json={"query": query1, "variables": variables1}, headers=headers)
print(f"Status: {resp1.status_code}")
print(f"Response: {json.dumps(resp1.json(), indent=2)}\n")

if resp1.status_code == 200 and "data" in resp1.json():
    # Test 2: Add dateString
    print("Test 2: Add dateString")
    query2 = """
    query Transcript($transcriptId: String!) {
      transcript(id: $transcriptId) {
        id
        title
        dateString
      }
    }
    """
    resp2 = requests.post(API_URL, json={"query": query2, "variables": variables1}, headers=headers)
    print(f"Status: {resp2.status_code}")
    print(f"Response: {json.dumps(resp2.json(), indent=2)}\n")

    # Test 3: Add speakers
    print("Test 3: Add speakers")
    query3 = """
    query Transcript($transcriptId: String!) {
      transcript(id: $transcriptId) {
        id
        title
        dateString
        speakers {
          id
          name
        }
      }
    }
    """
    resp3 = requests.post(API_URL, json={"query": query3, "variables": variables1}, headers=headers)
    print(f"Status: {resp3.status_code}")
    print(f"Response: {json.dumps(resp3.json(), indent=2)}\n")

    # Test 4: Add sentences
    print("Test 4: Add sentences (first 5 only)")
    query4 = """
    query Transcript($transcriptId: String!) {
      transcript(id: $transcriptId) {
        id
        title
        dateString
        sentences(limit: 5) {
          index
          speaker_name
          start_time
          end_time
          text
        }
      }
    }
    """
    resp4 = requests.post(API_URL, json={"query": query4, "variables": variables1}, headers=headers)
    print(f"Status: {resp4.status_code}")
    print(f"Response: {json.dumps(resp4.json(), indent=2)}")
