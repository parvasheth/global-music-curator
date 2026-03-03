import functions_framework
from ytmusicapi import YTMusic
from ytmusicapi.auth.oauth import OAuthCredentials
import google.generativeai as genai
import os
import json
import concurrent.futures

# --- AI Curator (The Brain) ---
class AICurator:
    def __init__(self, secrets_file="secrets.json"):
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
        
        # Construct the Prompt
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
        
        try:
            # Using specific parameters for deeper generation
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(temperature=0.7)
            )
            # Clean up response (remove markdown if present)
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            
            result = json.loads(text)
            print(f"AI returned analysis and {len(result.get('recommendations', []))} songs.")
            return result
        except Exception as e:
            print(f"AI Error: {e}")
            # Fallback
            return {"analysis": "Failed to analyze.", "recommendations": [{"title": "AI Failed", "artist": str(e)}]}

# --- Cloud Music Curator (The Hands) ---
class CloudMusicCurator:
    def __init__(self):
         # 1. Try Browser Headers (Most reliable)
        if os.path.exists("headers_auth.json"):
            print("Using headers_auth.json")
            self.yt = YTMusic("headers_auth.json")
            return

        # 2. Try OAuth (Fallback)
        auth_file = "oauth.json"
        if os.path.exists(auth_file):
            print("Using oauth.json")
            # Read JSON to get Client ID/Secret AND Clean it
            creds = None
            auth_dict = {}
            
            try:
                with open(auth_file, "r") as f:
                    data = json.load(f)
                    
                    # Extract Credentials
                    if "client_id" in data and "client_secret" in data:
                        creds = OAuthCredentials(
                            client_id=data["client_id"],
                            client_secret=data["client_secret"]
                        )
                    
                    # Create Sanatized Auth Dict
                    auth_dict = {k: v for k, v in data.items() if k not in ["client_id", "client_secret"]}
                    
            except Exception as e:
                print(f"Error reading auth file: {e}")

            if creds:
                 self.yt = YTMusic(auth=auth_dict, oauth_credentials=creds)
            else:
                 self.yt = YTMusic(auth_file)
        else:
            raise FileNotFoundError("No 'headers_auth.json' or 'oauth.json' found.")

    def search_song(self, title, artist):
        query = f"{title} {artist}"
        print(f"Searching for: {query}...")
        try:
            results = self.yt.search(query, filter="songs")
            if not results:
                results = self.yt.search(query, filter="videos")
            
            if results:
                print(f"  Found: {results[0]['title']} ({results[0]['videoId']})")
                return results[0]['videoId']
        except Exception as e:
            print(f"  Search Error: {e}")
        return None

    def create_playlist(self, title, description, song_list):
        print(f"Creating Playlist: {title}")
        
        try:
            playlist_id = self.yt.create_playlist(title, description)
            print(f"Created ID: {playlist_id}")
        except Exception as e:
            return f"Error creating playlist: {str(e)}"

        # 2. Add Songs (Parallelized to prevent Cloud Function timeout)
        video_ids = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            # Create a list of futures for our searches
            futures = []
            for song in song_list:
                t = song.get('title', '')
                a = song.get('artist', '')
                futures.append(executor.submit(self.search_song, t, a))
                
            # Collect results as they complete
            for future in concurrent.futures.as_completed(futures):
                try:
                    vid = future.result()
                    if vid:
                        video_ids.append(vid)
                except Exception as e:
                    print(f"Error in parallel search: {e}")

        # 3. Save
        if video_ids:
            try:
                # Deduplicate to be safe
                unique_ids = list(set(video_ids))
                
                self.yt.add_playlist_items(playlist_id, unique_ids)
                
                return f"Success! Created '{title}' with {len(unique_ids)} curated songs.\nURL: https://music.youtube.com/playlist?list={playlist_id}"
            except Exception as e:
                return f"Error adding items: {str(e)}"
        else:
            return f"Playlist created but no songs were found."

# --- Cloud Function Entry Point ---
@functions_framework.http
def music_bot(request):
    """HTTP Cloud Function."""
    
    # 1. Handle CORS Preflight Requests immediately
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Max-Age': '3600'
        }
        return ('', 204, headers)

    # Standard CORS headers for main response
    cors_headers = {
        'Access-Control-Allow-Origin': '*'
    }
    
    request_json = request.get_json(silent=True)
    request_args = request.args

    # 2. Parse Input
    mood = "Unknown Mood"
    songs = []

    if request_json and 'mood' in request_json:
        mood = request_json['mood']
        songs = request_json.get('songs', [])
    elif request_args and 'mood' in request_args:
        mood = request_args['mood']
        songs_str = request_args.get('songs', "[]")
        try:
            songs = json.loads(songs_str)
        except:
            songs = songs_str
    
    if not songs and request.form.get('songs'):
        songs = request.form.get('songs')
        mood = request.form.get('mood', mood)

    if not songs:
         return ('Please provide "songs" list in JSON body or Form data.', 400, cors_headers)

    # 3. Run AI Brain
    try:
        brain = AICurator()
        # If songs is a string (from Shortcut), clean it
        if isinstance(songs, str):
            songs_list = [s.strip() for s in songs.replace('\n', ',').split(',') if s.strip()]
        else:
            songs_list = songs
            
        songs_text = ", ".join(songs_list) if isinstance(songs_list, list) else str(songs_list)
        
        ai_result = brain.curate(mood, songs_list)
        curated_songs = ai_result.get("recommendations", [])
        sonic_analysis = ai_result.get("analysis", "No analysis available.")
        
    except Exception as e:
        return f"AI Brain Error: {str(e)}", 500

    # 3. Run Music Hands
    try:
        curator = CloudMusicCurator()
        result_msg = curator.create_playlist(
            title=f"{mood} Global Explorer",
            description=f"AI Curated for mood: {mood}. Based on: {songs_text[:100]}...",
            song_list=curated_songs
        )
        
        # Parse result_msg to extract playlist ID if successful
        playlist_url = "#"
        if "URL: " in result_msg:
            playlist_url = result_msg.split("URL: ")[1].strip()
            
        success_count = 0
        if "with " in result_msg and " curated songs" in result_msg:
            try:
                success_count = int(result_msg.split("with ")[1].split(" curated songs")[0])
            except:
                success_count = len(curated_songs)

        html_response = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                    background-color: #121212;
                    color: #ffffff;
                    margin: 0;
                    padding: 20px;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                }}
                .container {{
                    background-color: #1e1e1e;
                    border-radius: 12px;
                    padding: 24px;
                    max-width: 600px;
                    width: 100%;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.3);
                }}
                h1 {{
                    color: #1DB954; /* Music App Green */
                    font-size: 24px;
                    margin-top: 0;
                    border-bottom: 2px solid #333;
                    padding-bottom: 10px;
                }}
                h2 {{
                    font-size: 16px;
                    color: #aaaaaa;
                    margin-top: 20px;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }}
                p {{
                    line-height: 1.6;
                    color: #eeeeee;
                }}
                .highlight {{
                    color: #1DB954;
                    font-weight: bold;
                }}
                .analysis-box {{
                    background-color: #2a2a2a;
                    border-left: 4px solid #1DB954;
                    padding: 15px;
                    margin: 15px 0;
                    border-radius: 0 8px 8px 0;
                    font-style: italic;
                    color: #dddddd;
                }}
                .btn {{
                    display: block;
                    width: 100%;
                    padding: 15px;
                    background-color: #1DB954;
                    color: #ffffff;
                    text-align: center;
                    text-decoration: none;
                    font-size: 18px;
                    font-weight: bold;
                    border-radius: 25px;
                    margin-top: 25px;
                    transition: background-color 0.2s;
                }}
                .btn:hover {{
                    background-color: #1ed760;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Curation Complete!</h1>
                
                <p>Successfully curated <span class="highlight">{success_count} songs</span> for your requested vibe: <span class="highlight">{mood}</span>.</p>
                
                <h2>Input DNA</h2>
                <p>{songs_text}</p>
                
                <h2>Sonic Analysis</h2>
                <div class="analysis-box">
                    "{sonic_analysis}"
                </div>
                
                <a href="{playlist_url}" class="btn">Open Playlist</a>
            </div>
        </body>
        </html>
        """
        
        # If it failed, show the basic message
        if "Error" in result_msg or "but no songs" in result_msg:
             return (result_msg, 500, cors_headers)
             
        # Return HTML
        custom_headers = {'Content-Type': 'text/html; charset=utf-8'}
        custom_headers.update(cors_headers)
        return (html_response, 200, custom_headers)
    except Exception as e:
        return (f"System Error: {str(e)}", 500, cors_headers)
