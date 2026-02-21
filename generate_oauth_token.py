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

print("\n[SUCCESS] 'oauth.json' created! This file contains your permanent Refresh Token.")
