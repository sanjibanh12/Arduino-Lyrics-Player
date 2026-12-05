# Arduino Lyrics Player

A hardware and software project that displays synchronized song lyrics
on an Arduino-powered 16x2 LCD while music plays through MPV.

The project combines Python, MPV, LRCLIB, Arduino UNO and a local
Flask web dashboard.

## Features

- Synchronized lyrics retrieval using LRCLIB.
- MPV playback integration through its IPC interface.
- Romanized Hindi lyrics support.
- Arduino UNO and 16x2 LCD lyrics display.
- Live desktop dashboard built with Flask, HTML, CSS and JavaScript.
- Playback status and controls through the dashboard.
- Automatic LCD updates through serial communication.

## Project Architecture

MPV Player
    |
    v
Python Lyrics Engine
    |
    +------> LRCLIB API
    |
    +------> Arduino UNO ------> 16x2 LCD
    |
    +------> Flask Dashboard --> Firefox / Web Browser

## Hardware Requirements

- Arduino UNO
- 16x2 LCD display
- 10k potentiometer for LCD contrast
- Resistor for LCD backlight (as required by the display)
- Jumper wires
- USB cable

## LCD Wiring

| LCD Pin | Arduino UNO |
|---|---|
| RS | D12 |
| E | D11 |
| D4 | D5 |
| D5 | D4 |
| D6 | D3 |
| D7 | D2 |
| VSS | GND |
| VDD | 5V |
| RW | GND |
| V0 | Potentiometer wiper |
| LED+ | 5V through suitable resistor |
| LED- | GND |

## Software Requirements

- Python 3
- MPV media player
- yt-dlp
- Arduino IDE
- Firefox or another modern browser

## Installation

Clone the repository:

    git clone https://github.com/YOUR_USERNAME/Arduino-Lyrics-Player.git
    cd Arduino-Lyrics-Player

Create a virtual environment:

    python -m venv .venv
    source .venv/bin/activate

Install Python dependencies:

    pip install -r requirements.txt

Configure MPV IPC by adding this to:

    ~/.config/mpv/mpv.conf

    input-ipc-server=/tmp/mpvsocket

Upload the Arduino sketch:

    arduino/lcd_lyrics_player/lcd_lyrics_player.ino

Connect the Arduino and LCD.

## Running the Application

Start MPV with its IPC configuration and play a song.

Start the lyrics engine:

    python mpv_lyrics_player.py

In another terminal, start the dashboard:

    cd web_interface
    python app.py

Open the dashboard:

    http://127.0.0.1:5000/

## Project Structure

    Arduino-Lyrics-Player/
    ├── arduino/
    │   └── lcd_lyrics_player/
    │       └── lcd_lyrics_player.ino
    ├── docs/
    ├── firefox-extension/
    ├── screenshots/
    ├── tests/
    ├── web_interface/
    │   ├── static/
    │   ├── templates/
    │   └── app.py
    ├── mpv_lyrics_player.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Current Limitations

- Lyrics availability and synchronization depend on LRCLIB results.
- Some songs or alternate versions may not have accurate synchronized lyrics.
- The current hardware display is limited to 16 characters per line.
- The application currently targets a local desktop environment.

## Future Improvements

- Improve song and version matching.
- Improve lyric synchronization accuracy.
- Add more language support.
- Improve dashboard customization.
- Add installation and setup automation.

## License

MIT License. See LICENSE for details.
