
import json
import os
import re
import socket
import time
import urllib.parse
import urllib.request
import textwrap
from difflib import SequenceMatcher

import serial
from serial.tools import list_ports
from indic_transliteration import sanscript


# ---------------- CONFIGURATION ----------------
LYRICS_OFFSET = 0.3

MPV_SOCKET = "/tmp/mpvsocket"
def find_arduino_port():
    ports = [
        port.device
        for port in list_ports.comports()
        if port.device.startswith(("/dev/ttyACM", "/dev/ttyUSB"))
    ]

    if not ports:
        raise RuntimeError(
            "Arduino not found. Connect the Arduino and restart the player."
        )

    if len(ports) > 1:
        raise RuntimeError(
            f"Multiple serial devices found: {ports}. "
            "Disconnect other serial devices and retry."
        )

    print(f"Arduino detected at: {ports[0]}")
    return ports[0]
BAUD_RATE = 9600

LCD_WIDTH = 16
POLL_INTERVAL = 0.25

USER_AGENT = "ArduinoLyricsPlayer/4.0"

DASHBOARD_STATE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "web_interface",
    "lyrics_state.json"
)

# ------------------------------------------------


def has_devanagari(text):
    return bool(re.search(r"[\u0900-\u097F]", str(text)))


def romanize(text):
    text = str(text or "")

    if not has_devanagari(text):
        return text

    return sanscript.transliterate(
        text,
        sanscript.DEVANAGARI,
        sanscript.ITRANS
    ).lower()


def clean_text(value):
    value = romanize(value).lower()

    value = re.sub(
        r"\b(?:ft|feat|featuring)\.?\b.*$",
        "",
        value
    )

    value = re.sub(r"[^a-z0-9 ]", " ", value)

    return " ".join(value.split())


def clean_video_title(value):
    """Remove common YouTube title decorations."""

    value = str(value or "").strip()

    value = re.sub(
        r"\s*[\[(](?:official\s+)?"
        r"(?:music\s+video|video|audio|lyrics?|"
        r"lyric\s+video|visualizer|4k|hd|"
        r"remastered|live|full\s+song)"
        r"[\])]\s*",
        " ",
        value,
        flags=re.IGNORECASE
    )

    value = re.sub(
        r"\s+(?:official\s+music\s+video|"
        r"official\s+video|official\s+audio|"
        r"lyric\s+video|lyrics|audio)\s*$",
        "",
        value,
        flags=re.IGNORECASE
    )

    return " ".join(value.split()).strip(" -|:")


# ---------------- MPV CONNECTION ----------------


class MPVConnection:

    def __init__(self):
        self.sock = socket.socket(
            socket.AF_UNIX,
            socket.SOCK_STREAM
        )

        self.sock.settimeout(3)
        self.sock.connect(MPV_SOCKET)

        self.reader = self.sock.makefile("r")
        self.request_id = 0

    
    def get_property(self, name):

        current_request_id = self.request_id
        self.request_id += 1

        command = {
            "command": ["get_property", name],
            "request_id": current_request_id
        }

        self.sock.sendall(
            (json.dumps(command) + "\n").encode()
        )

        while True:

            line = self.reader.readline()

            if not line:
                raise ConnectionError(
                    "MPV closed the connection."
                )

            try:
                response = json.loads(line)
            except json.JSONDecodeError:
                continue

            # Ignore unsolicited MPV events and responses
            # belonging to other requests.
            if response.get("request_id") != current_request_id:
                continue

            if response.get("error") != "success":
                return None

            return response.get("data")

    def close(self):
        self.reader.close()
        self.sock.close()


# ---------------- SONG IDENTIFICATION ----------------


def get_song_details(media_title):
    """
    Understand different YouTube title formats.

    Artist - Song
    Song - Artist
    Song | Artist | Cast | Production
    Song name only

    Artist is optional. Unknown artist must not stop searching.
    """

    title = clean_video_title(media_title)

    # Pipe-separated YouTube titles.
    if "|" in title:

        parts = [
            clean_video_title(part)
            for part in title.split("|")
        ]

        parts = [part for part in parts if part]

        if len(parts) >= 2:
            song_title = parts[0]
            possible_artist = parts[1]

            print("Detected pipe-separated title.")
            print("Possible song:", song_title)
            print("Possible artist:", possible_artist)

            return possible_artist, song_title

        return None, title

    # Traditional Artist - Song format.
    if " - " in title:

        parts = title.split(" - ", 1)

        first = clean_video_title(parts[0])
        second = clean_video_title(parts[1])

        if first and second:
            return first, second

    # No reliable artist information.
    return None, title


def similarity(first, second):

    first = clean_text(first)
    second = clean_text(second)

    if not first or not second:
        return 0.0

    return SequenceMatcher(
        None,
        first,
        second
    ).ratio()


def make_search_queries(artist, title):
    """Generate multiple search attempts without assuming artist."""

    queries = []

    title_variants = list(dict.fromkeys([
        title,
        romanize(title),
        clean_video_title(title)
    ]))

    artist_variants = []

    if artist:
        artist_variants = list(dict.fromkeys([
            artist,
            romanize(artist)
        ]))

    for title_variant in title_variants:

        if not title_variant.strip():
            continue

        # Title-only search is always included.
        queries.append(title_variant)

        for artist_variant in artist_variants:

            if artist_variant.strip():
                queries.append(
                    artist_variant + " " + title_variant
                )

    return list(dict.fromkeys(queries))


# ---------------- LRCLIB SEARCH ----------------


def search_lrclib(artist, title):

    queries = make_search_queries(artist, title)

    results_by_id = {}

    for query_text in queries:

        query = urllib.parse.urlencode({
            "q": query_text
        })

        url = (
            "https://lrclib.net/api/search?"
            + query
        )

        request = urllib.request.Request(
            url,
            headers={"User-Agent": USER_AGENT}
        )

        print("\nLRCLIB search:", query_text)

        try:

            with urllib.request.urlopen(
                request,
                timeout=20
            ) as response:

                results = json.loads(
                    response.read().decode()
                )

            for item in results:

                if not item.get("syncedLyrics"):
                    continue

                key = (
                    item.get("artistName"),
                    item.get("trackName"),
                    item.get("duration")
                )

                results_by_id[key] = item

        except Exception as error:

            print("Search attempt failed:", error)

    candidates = list(results_by_id.values())

    if not candidates:
        raise ValueError(
            "No synchronized lyrics found on LRCLIB."
        )

    return candidates


# ---------------- MATCHING ENGINE ----------------


def select_best_match(artist, title, video_duration):

    candidates = search_lrclib(
        artist,
        title
    )

    scored = []

    for item in candidates:

        candidate_artist = item.get("artistName", "")
        candidate_title = item.get("trackName", "")
        candidate_duration = item.get("duration")

        title_score = max(
            similarity(title, candidate_title),
            similarity(romanize(title), candidate_title)
        )

        if artist:

            artist_score = max(
                similarity(artist, candidate_artist),
                similarity(romanize(artist), candidate_artist)
            )

        else:
            # Unknown artist should not disqualify a candidate.
            artist_score = 0.5

        if (
            video_duration
            and candidate_duration
            and video_duration > 0
            and candidate_duration > 0
        ):

            duration_difference = abs(
                video_duration - candidate_duration
            )

            duration_similarity = max(
                0,
                1 - (
                    duration_difference
                    / max(video_duration, candidate_duration)
                )
            )

        else:

            duration_difference = None
            duration_similarity = 0.5

        if artist:

            total_score = (
                title_score * 0.60
                + artist_score * 0.25
                + duration_similarity * 0.15
            )

        else:

            total_score = (
                title_score * 0.80
                + duration_similarity * 0.20
            )

        scored.append((
            total_score,
            title_score,
            artist_score,
            item,
            duration_difference
        ))

    scored.sort(
        key=lambda entry: entry[0],
        reverse=True
    )

    best_score, title_score, artist_score, best, difference = scored[0]

    print("\nBest LRCLIB candidate:")
    print("Artist:", best.get("artistName"))
    print("Title:", best.get("trackName"))
    print("LRCLIB duration:", best.get("duration"))
    print("Video duration:", video_duration)
    print("Title similarity:", round(title_score, 3))
    print("Artist similarity:", round(artist_score, 3))
    print("Overall score:", round(best_score, 3))

    # Require a reasonable title match.
    if title_score < 0.50:

        raise ValueError(
            "No reliable song-title match. "
            "Best candidate was: "
            + str(best.get("trackName"))
        )

    # Avoid accepting a substantially different artist.
    if artist and artist_score < 0.25 and title_score < 0.75:

        raise ValueError(
            "Song title matched, but artist confidence is too low."
        )

    if best_score < 0.40:

        raise ValueError(
            "Overall matching confidence is too low."
        )

    print("\nSelected lyrics:")
    print(best.get("artistName"), "-", best.get("trackName"))

    return best


# ---------------- LYRICS PROCESSING ----------------


def parse_lrc(lrc_text):

    entries = []

    pattern = re.compile(
        r"\[(\d{2}):(\d{2})(?:\.(\d{1,3}))?\]"
    )

    for line in lrc_text.splitlines():

        matches = pattern.findall(line)

        if not matches:
            continue

        lyric = pattern.sub("", line).strip()

        for minutes, seconds, fraction in matches:

            timestamp = (
                int(minutes) * 60
                + int(seconds)
            )

            if fraction:

                timestamp += int(fraction) / (
                    10 ** len(fraction)
                )

            entries.append((timestamp, lyric))

    entries.sort(key=lambda item: item[0])

    if not entries:
        raise ValueError(
            "No valid synchronized lyric timestamps found."
        )

    return entries


def adjust_timestamps(
    lyrics,
    original_duration,
    video_duration
):

    if not original_duration or not video_duration:
        print("Duration unavailable; keeping original timestamps.")
        return lyrics

    if original_duration <= 0 or video_duration <= 0:
        return lyrics

    ratio = video_duration / original_duration

    print("Duration ratio:", round(ratio, 4))

    # Only apply a small correction.
    if 0.90 <= ratio <= 1.10:

        print("Applying small duration correction.")

        return [
            (timestamp * ratio, lyric)
            for timestamp, lyric in lyrics
        ]

    print(
        "Large duration difference detected. "
        "Keeping original timestamps."
    )

    return lyrics


def fetch_lyrics(artist, title, video_duration):

    song = select_best_match(
        artist,
        title,
        video_duration
    )

    lyrics = parse_lrc(song["syncedLyrics"])

    print("Loaded", len(lyrics), "lyric entries.")
    print("Using original synchronized timestamps.")

    return lyrics

def find_current_lyric(lyrics, position):

    current = None

    for timestamp, lyric in lyrics:

        if position >= timestamp:
            current = lyric
        else:
            break

    return current


# ---------------- LCD DISPLAY ----------------


def format_lcd(lyric):

    if not lyric:
        return "Waiting for lyric", ""

    lyric = romanize(lyric)

    lyric = lyric.replace("|", "/").replace("\r", " ")
    lyric = " ".join(lyric.split())

    lyric = lyric.encode(
        "ascii",
        errors="replace"
    ).decode("ascii")

    lines = textwrap.wrap(
        lyric,
        width=LCD_WIDTH,
        break_long_words=True,
        break_on_hyphens=False
    )

    if not lines:
        return "", ""

    line1 = lines[0]
    line2 = lines[1] if len(lines) > 1 else ""

    return line1, line2


def send_to_lcd(arduino, line1, line2):

    line1 = line1[:LCD_WIDTH].ljust(LCD_WIDTH)
    line2 = line2[:LCD_WIDTH].ljust(LCD_WIDTH)

    message = f"{line1}|{line2}\n"

    arduino.write(
        message.encode("ascii", errors="replace")
    )


# ---------------- DASHBOARD STATE ----------------


def write_dashboard_state(
    title,
    position,
    duration,
    paused,
    lyrics,
    line1,
    line2,
    status="ready",
    error=None
):
    """
    Publish the existing lyrics engine's state for Flask.

    This function does not communicate with the Arduino.
    """

    if position is None:
        position = 0

    current_index = -1

    for index, (timestamp, lyric) in enumerate(lyrics):

        if position - 0.3  >= timestamp:
            current_index = index
        else:
            break

    previous_lyric = (
        lyrics[current_index - 1][1]
        if current_index > 0 else ""
    )

    current_lyric = (
        lyrics[current_index][1]
        if current_index >= 0 else ""
    )

    next_index = current_index + 1

    next_lyric = (
        lyrics[next_index][1]
        if next_index < len(lyrics) else ""
    )

    state = {
        "engine_running": status != "stopped",
        "mpv_connected": True,
        "title": title or "",
        "position": position,
        "duration": duration,
        "paused": bool(paused),
        "lyrics_loaded": bool(lyrics),
        "status": status,
        "error": error,
        "previous": romanize(previous_lyric),
        "current": romanize(current_lyric),
        "next": romanize(next_lyric),
        "lcd_line1": line1[:LCD_WIDTH].ljust(LCD_WIDTH),
        "lcd_line2": line2[:LCD_WIDTH].ljust(LCD_WIDTH),
        "updated_at": time.time()
    }

    temporary_file = DASHBOARD_STATE_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:

        json.dump(
            state,
            file,
            ensure_ascii=False
        )

    # Atomic replacement prevents Flask from reading a partial file.
    os.replace(
        temporary_file,
        DASHBOARD_STATE_FILE
    )


# ---------------- MAIN APPLICATION ----------------


def main():

    print("====================================")
    print(" UNIVERSAL MULTILINGUAL LYRICS")
    print("====================================")

    print("\nHindi transliteration: Enabled")
    print("English lyrics: Enabled")
    print("Artist-independent search: Enabled")
    print("Multiple title formats: Enabled")
    print("Dashboard integration: Enabled")

    print("\nConnecting to MPV...")

    mpv = MPVConnection()

    print("MPV connected!")

    print("\nConnecting to Arduino...")

    arduino = serial.Serial(
        find_arduino_port(),
        BAUD_RATE,
        timeout=1
    )

    time.sleep(2)

    print("Arduino connected!")

    send_to_lcd(
        arduino,
        "Lyrics Player",
        "Starting..."
    )

    active_key = None
    lyrics = []
    last_display = None
    last_status = None

    write_dashboard_state(
        "",
        0,
        None,
        False,
        [],
        "Lyrics Player",
        "Starting...",
        status="waiting"
    )

    try:

        while True:

            media_title = mpv.get_property("media-title")
            media_path = mpv.get_property("path")
            duration = mpv.get_property("duration")
            position = mpv.get_property("time-pos")
            paused = mpv.get_property("pause")

            if not media_title or position is None:

                if last_status != "waiting":

                    print("\nWaiting for MPV video...")

                    send_to_lcd(
                        arduino,
                        "Lyrics Player",
                        "Waiting for MPV"
                    )

                    last_status = "waiting"
                    last_display = None

                write_dashboard_state(
                    "",
                    position,
                    duration,
                    paused,
                    [],
                    "Lyrics Player",
                    "Waiting for MPV",
                    status="waiting"
                )

                time.sleep(POLL_INTERVAL)
                continue

            track_key = (media_title, media_path)

            if track_key != active_key:

                active_key = track_key
                lyrics = []
                last_display = None

                print("\n\nDetected:", media_title)

                artist, title = get_song_details(
                    media_title
                )

                print("\nSong identification:")
                print("Artist:", artist or "Unknown")
                print("Title:", title)

                try:

                    write_dashboard_state(
                        media_title,
                        position,
                        duration,
                        paused,
                        [],
                        "Loading lyrics",
                        "Please wait...",
                        status="loading"
                    )

                    lyrics = fetch_lyrics(
                        artist,
                        title,
                        duration
                    )

                    last_status = "ready"

                except Exception as error:

                    print("\nLyrics error:", error)

                    send_to_lcd(
                        arduino,
                        "Lyrics unavailable",
                        "Check terminal"
                    )

                    write_dashboard_state(
                        media_title,
                        position,
                        duration,
                        paused,
                        [],
                        "Lyrics unavailable",
                        "Check terminal",
                        status="error",
                        error=str(error)
                    )

                    last_status = "error"
                    time.sleep(2)
                    continue

            if lyrics:

                adjusted_position = max(0, position - LYRICS_OFFSET)

                lyric = find_current_lyric(
                    lyrics,
                    adjusted_position
                )

                if lyric is None:

                    line1 = "Instrumental"
                    line2 = ""

                else:

                    line1, line2 = format_lcd(lyric)

                display = (line1, line2)

                if display != last_display:

                    send_to_lcd(
                        arduino,
                        line1,
                        line2
                    )

                    last_display = display

                    print(
                        f"\r{position:7.2f}s | "
                        f"{'PAUSED' if paused else 'PLAYING'} | "
                        f"{line1} {line2}",
                        end="",
                        flush=True
                    )

                # Publish state every polling cycle, even if the
                # LCD text has not changed.
                write_dashboard_state(
                    media_title,
                    position,
                    duration,
                    paused,
                    lyrics,
                    line1,
                    line2,
                    status="ready"
                )

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:

        print("\n\nLyrics player stopped.")

    finally:

        try:

            send_to_lcd(
                arduino,
                "Lyrics Player",
                "Stopped"
            )

            write_dashboard_state(
                "",
                0,
                None,
                False,
                [],
                "Lyrics Player",
                "Stopped",
                status="stopped"
            )

        except Exception:
            pass

        arduino.close()
        mpv.close()

        print("\nConnections closed.")


if __name__ == "__main__":
    main()

