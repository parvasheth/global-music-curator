# 🌍 Global Music Curator (AI-Powered)

An intelligent, mobile-triggered music discovery engine that uses Google's Gemini AI to analyze the sonic DNA of your favorite songs and automatically builds a Youtube Music playlist of "Hidden Gems" from around the world.

## 🚀 How It Works
1. **The Trigger:** You share a mood and a few reference songs via a mobile shortcut (iOS Shortcuts / Android HTTP Request).
2. **The "Brain" (Gemini AI):** The system deeply deconstructs the 'Sonic Texture' and 'Emotional Complexity' of your reference songs. It acts as an Ethnomusicologist, scouring across global sub-genres to find 15 parallel-universe matches.
3. **The "Hands" (ytmusicapi):** A Python script hosted on Google Cloud Functions takes the AI's recommendations, searches YouTube Music, and automatically generates a public playlist in your account.
4. **The UI:** The cloud function returns a sleek, beautiful mobile-optimized HTML page presenting the AI's sonic analysis and a direct link to the new playlist.

## 🛠️ Architecture & Tech Stack
*   **Language:** Python
*   **Hosting:** Google Cloud Functions (HTTP Trigger)
*   **AI Engine:** Google Gemini (`gemini-3.1-pro-preview` via `google-generativeai`)
*   **Music API:** `ytmusicapi` (Browser Headers Authentication)
*   **Frontend:** Minimalist inline HTML/CSS returned directly to the mobile shortcut.

## 📂 Repository Structure
*   `CloudDeployment/main.py`: The core Cloud Function containing both the `AICurator` engine and the `CloudMusicCurator` API logic.
*   `CloudDeployment/requirements.txt`: Python dependencies.
*   `test_gemini.py`: A local testing script to validate the AI prompt's ethnomusicological reasoning.

## 🔒 Security Note
This repository does not contain authentication files. To run your own instance, you must provide your own:
*   `secrets.json` (Containing your `GEMINI_API_KEY`)
*   `headers_auth.json` (Your YouTube Music browser session cookie)

## 💡 Prompt Engineering
The core AI prompt forces Gemini to discard mainstream curation algorithms. It imposes a "Different but Close" rule: enforcing a 70% sonic match (rhythm/instrumentation) while demanding a 30% cultural pivot (language/scale).

---
*Built to explore the world through music.*
