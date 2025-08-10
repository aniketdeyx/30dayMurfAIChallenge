#!/usr/bin/env python3
"""
Test Murf.ai API directly to debug the issue
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

MURF_API_KEY = os.getenv("MURF_API_KEY")
MURF_ENDPOINT = "https://api.murf.ai/v1/speech/generate"

def test_murf_api():
    if not MURF_API_KEY:
        print("❌ MURF_API_KEY not found in environment")
        return
    
    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    body = {"voiceId": "en-US-natalie", "text": "Hello, this is a test."}
    
    print("🧪 Testing Murf.ai API...")
    print(f"🔑 API Key: {MURF_API_KEY[:10]}...")
    print(f"📝 Test text: {body['text']}")
    print(f"🎯 Endpoint: {MURF_ENDPOINT}")
    
    try:
        response = requests.post(MURF_ENDPOINT, headers=headers, json=body, timeout=30)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📋 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS!")
            print(f"🔊 Audio URL: {result.get('audioFile', 'Not found')}")
        else:
            print("❌ FAILED!")
            print(f"Response Text: {response.text}")
            try:
                error_json = response.json()
                print(f"Error JSON: {error_json}")
            except:
                print("Could not parse response as JSON")
                
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_murf_api()
