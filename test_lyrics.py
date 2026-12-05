import urllib.request
import urllib.parse
import json
import re

TRACK = "Can't Tell Me Nothing"
ARTIST = "Kanye West"

params = urllib.parse.urlencode({
    "track_name": TRACK,
    "artist_name": ARTIST
})

url = "https://lrclib.net/api/get?" + params

request = urllib.request.Request(
    url,
    headers={
        "User-Agent": "ArduinoLyricsPlayer/1.0"
    }
)

try:
    with urllib.request.urlopen(request, timeout=15) as response:
        song = json.loads(response.read().decode())

    synced_lyrics = song.get("syncedLyrics")

    print("\nLRCLIB connection successful!")
    print("Song:", song.get("trackName"))
    print("Artist:", song.get("artistName"))
    print("Duration:", song.get("duration"), "seconds")

    if not synced_lyrics:
        print("\nNo synchronized lyrics found.")
    else:
        timestamps = re.findall(
            r"\[(\d{2}):(\d{2})(?:\.(\d+))?\]",
            synced_lyrics
        )

        print("Synchronized lyrics: Available")
        print("Timestamped lines:", len(timestamps))

        if timestamps:
            first = timestamps[0]
            print(
                "First lyric timestamp:",
                f"{first[0]}:{first[1]}"
            )

except Exception as error:
    print("\nLyrics retrieval failed:")
    print(error)
