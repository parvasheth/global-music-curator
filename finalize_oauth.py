import json
import os

print("="*60)
print("      Finalize OAuth for Cloud")
print("="*60)
print("The Cloud Function needs your Client ID and Secret stored inside 'oauth.json'")
print("to refresh your session automatically.\n")

if not os.path.exists("oauth.json"):
    print("Error: 'oauth.json' not found. Run generate_oauth_token.py first.")
    exit(1)

try:
    with open("oauth.json", "r") as f:
        data = json.load(f)
except Exception as e:
    print(f"Error reading oauth.json: {e}")
    exit(1)

if "client_id" in data and "client_secret" in data:
    print("Good news! Your oauth.json already has the credentials.")
    print("You might just need to update main.py.")
    exit(0)

print("Please paste your credentials again (from Google Cloud Console):\n")
client_id = input("Enter Client ID: ").strip()
client_secret = input("Enter Client Secret: ").strip()

if not client_id or not client_secret:
    print("Error: content missing.")
    exit(1)

data["client_id"] = client_id
data["client_secret"] = client_secret

try:
    with open("oauth.json", "w") as f:
        json.dump(data, f, indent=4)
    print("\n[SUCCESS] 'oauth.json' updated!")
    print("Now it contains both the tokens AND the client keys.")
except Exception as e:
    print(f"Error saving file: {e}")
