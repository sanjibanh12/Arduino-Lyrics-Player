# System Architecture

## Overview

Arduino Lyrics Player uses a Python application as its central controller.

### Components

1. MPV: plays the audio or video and exposes playback information through IPC.
2. Python lyrics engine: retrieves synchronized lyrics from LRCLIB,
   selects the current lyric and handles transliteration.
3. Arduino UNO: receives two-line display messages over USB serial.
4. 16x2 LCD: displays the current lyric.
5. Flask dashboard: provides a local browser interface for playback
   information, lyrics and controls.

## Communication

### MPV to Python

The Python application communicates with MPV through its Unix-domain
IPC socket.

### Python to Arduino

Serial communication uses:

- Baud rate: 9600
- Message format: `line1|line2\n`
- Maximum LCD width: 16 characters per line

### Python to Dashboard

The Python engine writes dashboard state to a JSON file.
The Flask application reads that state and provides it through its API.

Flask does not open the Arduino serial port. The Python lyrics engine
is responsible for communicating with the Arduino.

## Lyrics Source

Synchronized lyrics are retrieved from LRCLIB when matching lyrics
are available. Accuracy depends on the selected song version and
the timestamps supplied by the lyrics source.
