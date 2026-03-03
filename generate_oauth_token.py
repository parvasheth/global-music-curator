from ytmusicapi import setup_oauth

print("="*60)
print("      Generate Permanent OAuth Token")
print("="*60)
print("Paste the credentials you created in Google Cloud Console.\n")

client_id = input("Enter Client ID: ").strip()
client_secret = input("Enter Client Secret: ").strip()

if not client_id or not client_secret:
    print("Error: Both Client ID and Secret are required.")
    exit(1)

print("\nStarting OAuth flow...")
# This uses the official OAuth flow with your custom client
setup_oauth(
    client_id=client_id,
    client_secret=client_secret,
    filepath="oauth.json",
    open_browser=True
)

import json
try:
    with open("oauth.json", "r") as f:
        data = json.load(f)
    # Inject credentials so ytmusicapi can refresh automatically
    data["client_id"] = client_id
    data["client_secret"] = client_secret
    with open("oauth.json", "w") as f:
        json.dump(data, f, indent=4)
except Exception as e:
    print(f"Warning: Could not inject Client ID/Secret into oauth.json: {e}")

print("\n[SUCCESS] 'oauth.json' created! This file contains your permanent Refresh Token.")
