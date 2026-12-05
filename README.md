
# Arduino Lyrics Player 🎵

A hardware-software integrated lyrics player that displays synchronized song lyrics on a physical **16×2 LCD** using an **Arduino UNO**, while providing a live desktop dashboard.

Built with Python, Arduino, MPV and Flask.

<p align="center">
  <img src="screenshots/dashboard.png" width="85%" alt="Arduino Lyrics Player dashboard">
</p>

<p align="center">
  <em>Live desktop dashboard</em>
</p>

## Hardware Demonstration

<p align="center">
  <img src="screenshots/hardware.jpg" width="65%" alt="Arduino UNO and 16x2 LCD hardware setup">
</p>

## ✨ Features

- **Synchronized Lyrics:** Retrieves synchronized lyrics using the LRCLIB API.
- **Physical Lyrics Display:** Displays lyrics on an Arduino UNO-powered 16×2 LCD.
- **Hindi Transliteration:** Converts Hindi Devanagari lyrics into Romanized Hindi.
- **MPV Integration:** Communicates with MPV through its IPC interface.
- **Desktop Dashboard:** Local web interface built using Flask, HTML, CSS and JavaScript.
- **Live Updates:** Displays current, previous and upcoming lyrics on the dashboard.
- **Serial Communication:** Sends lyric updates from Python to Arduino over USB.


## 🎬 Project Demonstration

Watch the Arduino Lyrics Player in action:

[▶ Watch Demo Video](demo/demo.mp4)


## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main lyrics engine |
| Arduino UNO | Hardware controller |
| C++ | Arduino firmware |
| MPV | Media playback |
| Flask | Local web backend |
| HTML, CSS, JavaScript | Desktop dashboard |
| LRCLIB API | Synchronized lyrics |
| PySerial | Serial communication |

## 🔌 Hardware Requirements

- Arduino UNO
- 16×2 LCD
- 10k potentiometer for LCD contrast
- Jumper wires
- USB cable
- Suitable LCD backlight resistor

## 🔧 LCD Wiring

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
| LED+ | 5V through resistor |
| LED- | GND |

## 🏗️ Architecture

```text
             MPV Media Player
                    |
                    v
             Python Lyrics Engine
                    |
          +---------+---------+
          |                   |
          v                   v
     LRCLIB API          Flask Backend
          |                   |
          v                   v
     Lyrics Selection    Web Dashboard
          |
          v
      USB Serial
          |
          v
      Arduino UNO
          |
          v
       16×2 LCD
```

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/sanjibanh12/Arduino-Lyrics-Player.git
cd Arduino-Lyrics-Player
```

### 2. Create a Python environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install system software

Install MPV and yt-dlp using your Linux distribution's package manager.

### 5. Configure MPV IPC

Add the following to `~/.config/mpv/mpv.conf`:

```ini
input-ipc-server=/tmp/mpvsocket
```

### 6. Upload Arduino firmware

Open:

`arduino/lcd_lyrics_player/lcd_lyrics_player.ino`

Upload it to your Arduino UNO using Arduino IDE.

Connect the LCD according to the wiring table.

### 7. Start the lyrics engine

```bash
python mpv_lyrics_player.py
```

### 8. Start the dashboard

Open another terminal:

```bash
cd web_interface
python app.py
```

Open your browser:

http://127.0.0.1:5000/

## 📁 Project Structure

```text
Arduino-Lyrics-Player/
│
├── arduino/
│   └── lcd_lyrics_player/
│       └── lcd_lyrics_player.ino
│
├── docs/
│   └── ARCHITECTURE.md
│
├── firefox-extension/
│
├── screenshots/
│   ├── dashboard.png
│   └── hardware.jpg
│
├── web_interface/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   └── app.py
│
├── mpv_lyrics_player.py
├── requirements.txt
├── LICENSE
└── README.md
```

## ⚠️ Current Limitations

- Lyrics availability depends on LRCLIB.
- Synchronization accuracy depends on the selected song version and source timestamps.
- The LCD is limited to 16 characters per line.
- The application is currently designed for local desktop use.

## 🔮 Future Improvements

- Improve song-version matching and lyric synchronization.
- Add support for more languages and scripts.
- Improve dashboard customization.
- Add automatic setup and installation.
- Expand hardware display options.

## 👨‍💻 Author

**Sanjiban Hembram**

GitHub: [@sanjibanh12](https://github.com/sanjibanh12)

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE).

