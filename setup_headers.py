import json
import sys
from ytmusicapi import setup

def save_manual_headers():
    print("\n" + "!"*60)
    print("      MANUAL ENTRY MODE")
    print("!"*60)
    print("It looks like the raw header paste didn't work.")
    print("Let's try pasting just the specific values we need.\n")
    
    print("1. Go back to that 'browse' request in Developer Tools.")
    print("2. Look specifically for the 'Request Headers' section.")
    print("3. Find the line that starts with 'cookie:'")
    print("4. Copy ONLY the value of the cookie (the long string after 'cookie: ').\n")
    
    cookie = input("Paste Cookie value here: ").strip()
    if not cookie:
        print("Error: Cookie cannot be empty.")
        return

    print("\nGreat. Now find 'user-agent' in the same section.")
    user_agent = input("Paste User-Agent value here: ").strip()
    if not user_agent:
        # Default fallback
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"

    # Default logic for x-goog-authuser
    auth_user = input("\nEnter 'x-goog-authuser' value (usually 0, press Enter for default '0'): ").strip()
    if not auth_user:
        auth_user = "0"

    headers = {
        "User-Agent": user_agent,
        "Accept": "*/*",
        "Content-Type": "application/json",
        "Cookie": cookie,
        "x-goog-authuser": auth_user,
        "origin": "https://music.youtube.com"
    }

    try:
        with open("headers_auth.json", "w") as f:
            json.dump(headers, f, indent=4)
        print("\n[SUCCESS] 'headers_auth.json' created successfully from manual entry!")
    except Exception as e:
        print(f"Error saving file: {e}")

def setup_headers_auth():
    print("="*60)
    print("      YouTube Music Authentication (Browser Headers)")
    print("="*60)
    print("INSTRUCTIONS:")
    print("1. Open https://music.youtube.com in Chrome/Edge/Firefox.")
    print("2. Login -> F12 (Dev Tools) -> Network Tab.")
    print("3. Filter for 'browse' -> Refresh Page.")
    print("4. Click the 'browse' request -> 'Headers' tab.")
    print("5. Scroll down to 'Request Headers'.")
    print("6. Copy EVERYTHING in 'Request Headers'.")
    print("7. Paste below and press Enter twice.")
    print("="*60)
    print("\nPaste your headers here:\n")
    
    try:
        # Capture multiline input
        lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            lines.append(line)
        raw_headers = "\n".join(lines)

        if not raw_headers.strip():
            print("No input detected.")
            save_manual_headers()
            return

        setup(filepath="headers_auth.json", headers_raw=raw_headers)
        print("\n[SUCCESS] Authentication complete! 'headers_auth.json' created.")
        
    except Exception as e:
        print(f"\n[ERROR] Parsing failed: {e}")
        save_manual_headers()

if __name__ == "__main__":
    setup_headers_auth()
