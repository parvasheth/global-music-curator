import requests
import json

print("="*60)
print("      Test Your Cloud Music Bot")
print("="*60)

url = input("Paste your Cloud Function URL here: ").strip()

if not url:
    print("Error: URL is required.")
    exit()

print(f"\nSending test request to: {url}...")

# Simple test payload
payload = {
    "mood": "Cloud Connectivity Test",
    "songs": ["Never Gonna Give You Up Rick Astley"] 
}

try:
    response = requests.post(url, json=payload)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print("\n[SUCCESS] Your Cloud Function is ALIVE!")
        print("You can now proceed to set up the Mobile Shortcut.")
    else:
        print("\n[FAIL] Something went wrong.")
        print("1. DId you set Authentication to 'Allow unauthenticated'?")
        print("2. Did you upload oauth.json?")
        print("Check the 'Logs' tab in Google Cloud Console for details.")
        
except Exception as e:
    print(f"\n[ERROR] Connection failed: {e}")
