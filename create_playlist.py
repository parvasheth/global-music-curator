from ytmusicapi import YTMusic
import sys
import os
# Force UTF-8 encoding for Windows consoles to handle global song titles
sys.stdout.reconfigure(encoding='utf-8')

# Curated List of Songs
SONGS = [
    {"title": "Wolf Totem", "artist": "The Hu"},
    {"title": "Navarasam", "artist": "Thaikkudam Bridge"},
    {"title": "Badi Sabah Olmadan", "artist": "Altın Gün"},
    {"title": "Entre Dos Tierras", "artist": "Héroes del Silencio"},
    {"title": "Karukara", "artist": "Avial"},
    {"title": "Chismiten", "artist": "Mdou Moctar"},
    {"title": "Dombıra", "artist": "Arslanbek Sultanbekov"},
    {"title": "Gimme Chocolate!!", "artist": "BABYMETAL"},
    {"title": "Matador", "artist": "Los Fabulosos Cadillacs"},
    {"title": "Smell of the Game", "artist": "Daisuke Ishiwatari"},
    {"title": "Was ist hier los?", "artist": "Eisbrecher"},
    {"title": "Barriers", "artist": "Bursters"},
    {"title": "Rangapura Vihaara", "artist": "Agam"},
    {"title": "Zitti e Buoni", "artist": "Måneskin"},
    {"title": "Fiesta Pagana", "artist": "Mägo de Oz"},
    {"title": "Baiana", "artist": "Barbatuques"},
    {"title": "Ambar", "artist": "Danza de la Cabra"},
    {"title": "Shooting Star", "artist": "BAGDAD CAFE THE trench town"},
    {"title": "Sinnerman (Felix da Housecat Remix)", "artist": "Nina Simone"},
    {"title": "Tunak Tunak Tun", "artist": "Daler Mehndi"}
]

PLAYLIST_NAME = "Running Workout Explorer"
PLAYLIST_DESCRIPTION = "A global power stomp playlist curated for high-energy running. Featuring folk-rock fusion and anthems from Mongolia, India, Turkey, Japan, and more."

def setup_client():
    """
    Sets up the YTMusic client. Checks for headers_auth.json.
    """
    auth_file = "headers_auth.json"
    if not os.path.exists(auth_file):
        print(f"Error: '{auth_file}' not found.")
        print("Please run 'python setup_headers.py' to set up authentication.")
        sys.exit(1)
    
    try:
        return YTMusic(auth_file)
    except Exception as e:
        print(f"Error initializing YTMusic: {e}")
        sys.exit(1)

def search_and_get_videoId(yt, song):
    """
    Searches for a song and returns the first result's videoId.
    """
    query = f"{song['title']} {song['artist']}"
    print(f"Searching for: {query}...")
    try:
        results = yt.search(query, filter="songs")
        if not results:
            # Try searching videos if songs return nothing (sometimes happens for niche tracks)
            results = yt.search(query, filter="videos")
        
        if results:
            video_id = results[0]['videoId']
            title = results[0]['title']
            print(f"  Found: {title} ({video_id})")
            return video_id
        else:
            print(f"  No results found for {query}")
            return None
    except Exception as e:
        print(f"  Error searching for {query}: {e}")
        return None

def create_playlist(yt):
    """
    Creates the playlist and adds songs.
    """
    print(f"Creating playlist: '{PLAYLIST_NAME}'...")
    try:
        playlist_id = yt.create_playlist(PLAYLIST_NAME, PLAYLIST_DESCRIPTION)
        print(f"Playlist created! ID: {playlist_id}")
    except Exception as e:
        print(f"Error creating playlist: {e}")
        return

    video_ids = []
    for song in SONGS:
        vid = search_and_get_videoId(yt, song)
        if vid:
            video_ids.append(vid)
    
    if video_ids:
        print(f"Adding {len(video_ids)} songs to playlist...")
        try:
            yt.add_playlist_items(playlist_id, video_ids)
            print("Done! Enjoy your Global Power Stomp.")
        except Exception as e:
            print(f"Error adding items: {e}")
    else:
        print("No songs were found to add.")

if __name__ == "__main__":
    yt = setup_client()
    create_playlist(yt)
