import os
import json
import google.generativeai as genai
import sys

# Force UTF-8 encoding for Windows console
sys.stdout.reconfigure(encoding='utf-8')

class AICurator:
    def __init__(self, secrets_file="secrets.json"):
        if not os.path.exists(secrets_file):
            # Try to find it in the parent dir since we run this locally
            secrets_file = "../secrets.json"
            
        if not os.path.exists(secrets_file):
            print("Warning: secrets.json not found.")
            self.api_key = None
            return

        try:
            with open(secrets_file, "r") as f:
                secrets = json.load(f)
                self.api_key = secrets.get("GEMINI_API_KEY")
        except Exception as e:
            print(f"Error reading secrets: {e}")
            self.api_key = None
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-3.1-pro-preview')

    def curate(self, mood, reference_songs):
        if not self.api_key:
            return [{"title": "Error: No API Key", "artist": "Check secrets.json"}]

        print(f"AI Curating for mood: {mood} and songs: {reference_songs}")
        
        songs_text = ", ".join(reference_songs) if isinstance(reference_songs, list) else str(reference_songs)
        
        prompt = f"""
        # Role: Elite Music Discovery Agent & Ethnomusicologist
        # Task: Analyze input DNA and find "Parallel Universe" matches from diverse global cultures.
        
        Input Context:
        While the user mentioned a mood ("{mood}"), your PRIMARY and most important focus must be an elite sonic analysis of these specific reference songs: {songs_text}

        1. Analysis Phase (Deep Deconstruction):
           - Deconstruct the 'Sonic Texture' of the inputs (e.g., 80s gated reverb, lo-fi hiss, warm Rhodes piano, specific drum patterns).
           - Identify the 'Emotional Complexity' (e.g., Bittersweet, Euphoric, Noir, or Pensive).

        2. Discovery Phase (Global/Regional Search):
           - Target Vibe: If the user's Mood explicitly limits the region or language (e.g., "Japanese Jazz", "French Underground"), restrict your curation to that specific region.
           - Global Mode: If the mood does not specify a region, search GLOBALLY across diverse cultures.
           - Artist Selection: Open to all artists. Mainstream, famous pop stars, legacy acts, or indie artists are all welcome as long as they fit the sonic DNA perfectly.
           - Language Rule: You MAY include songs in the same language as each other or the input songs. 

        3. The "Different but Close" Rule:
           - 70% Sonic Match: The rhythm, BPM, and core instrumentation must align perfectly with the inputs.
           - 30% Cultural Pivot: Seek a departure in scale, language, or cultural context from the original, EXCEPT when adhering to a user-specified region in the Mood.

        Output:
        Provide a RAW JSON object containing exactly 15 curated songs. Do not wrap in markdown code blocks. NO additional text.
        Format:
        {{
            "analysis": "A brief, compelling paragraph explaining the sonic texture and emotional complexity of the input songs that you used as the blueprint. DO NOT use any emojis or special characters.",
            "recommendations": [
                {{"title": "Song Name", "artist": "Artist Name"}},
                ... (exactly 15 songs)
            ]
        }}
        """
        
        print("\nSending prompt to Gemini...\n")
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(temperature=0.7)
            )
            print("Raw response:")
            print(response.text)
            
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            
            result = json.loads(text)
            recs = result.get('recommendations', [])
            print(f"\nSuccessfully parsed {len(recs)} songs.")
            return result
        except Exception as e:
            print(f"\nAI Error: {e}")
            return {"analysis": "Failed to analyze.", "recommendations": []}

if __name__ == "__main__":
    curator = AICurator()
    res = curator.curate("Running Workout", ["Mor Bani Thanghat Kare", "Castle of Glass Linkin Park"])
    print(json.dumps(res, indent=2, ensure_ascii=False))
