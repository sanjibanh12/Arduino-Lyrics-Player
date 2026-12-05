
const API_URL = "/api/mpv-status";
const TOGGLE_URL = "/api/mpv-toggle";
const LYRICS_API_URL = "/api/lyrics-status";

function formatTime(seconds) {
    if (seconds === null || seconds === undefined || !Number.isFinite(seconds)) {
        return "00:00";
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return `${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`;
}

function updateConnection(connected) {
    const card = document.querySelector(".mpv-icon")?.closest(".connection-card");

    if (!card) return;

    card.querySelector("h3").textContent =
        connected ? "Connected" : "Not connected";

    card.querySelector(".muted").textContent =
        connected ? "MPV player detected" : "Waiting for MPV";

    card.querySelector(".status-indicator")
        .classList.toggle("offline", !connected);
}

function updateSong(data) {
    const title = document.querySelector("#song-title");
    const subtitle = document.querySelector("#song-status");
    const progress = document.querySelector("#progress-fill");
    const currentTime = document.querySelector("#current-time");
    const totalTime = document.querySelector("#total-time");
    const playButton = document.querySelector(".play-button");
    const controlNote = document.querySelector(".control-note");

    updateConnection(data.connected);

    if (!data.connected) {
        title.textContent = "No song playing";
        subtitle.textContent = "Start a song in MPV to see its information here.";
        progress.style.width = "0%";
        currentTime.textContent = "00:00";
        totalTime.textContent = "00:00";
        playButton.textContent = "▶";
        playButton.disabled = true;
        controlNote.textContent = "MPV is not connected.";
        return;
    }

    title.textContent = data.title || "Unknown title";
    subtitle.textContent = data.paused ? "Playback paused" : "Playing now";

    const position = data.position || 0;
    const duration = data.duration || 0;

    const percentage = duration > 0
        ? Math.min(100, (position / duration) * 100)
        : 0;

    progress.style.width = `${percentage}%`;

    currentTime.textContent = formatTime(position);
    totalTime.textContent = formatTime(duration);

    playButton.textContent = data.paused ? "▶" : "Ⅱ";
    playButton.disabled = false;

    controlNote.textContent = data.paused
        ? "Playback is paused."
        : "Playing through MPV.";
}

function updateLyricsConnection(running, status) {
    const card = document.querySelector(".lyrics-icon")?.closest(".connection-card");

    if (!card) return;

    const heading = card.querySelector("h3");
    const detail = card.querySelector(".muted");
    const indicator = card.querySelector(".status-indicator");

    if (running) {
        heading.textContent = "Connected";
        detail.textContent = "Lyrics engine running";
        indicator.classList.remove("offline");
    } else {
        heading.textContent = "Not running";
        detail.textContent = status === "stale"
            ? "Lyrics engine stopped responding"
            : "Waiting for Python lyrics engine";
        indicator.classList.add("offline");
    }
}

function updateLyrics(data) {
    const display = document.querySelector(".lyrics-display");
    const lcdScreen = document.querySelector(".lcd-screen");

    if (!display || !lcdScreen) return;

    updateLyricsConnection(data.engine_running, data.status);

    const previous = data.previous || "";
    const current = data.current || "";
    const next = data.next || "";

    display.replaceChildren();

    const previousLine = document.createElement("p");
    previousLine.className = "lyric-muted";
    previousLine.textContent = previous || " ";

    const currentLine = document.createElement("h2");
    currentLine.textContent = current || "Waiting for lyrics...";

    const nextLine = document.createElement("p");
    nextLine.className = "lyric-muted";
    nextLine.textContent = next || " ";

    display.append(previousLine, currentLine, nextLine);

    const lcdLines = [
        data.lcd_line1 || "Waiting for song...",
        data.lcd_line2 || ""
    ];

    lcdScreen.replaceChildren();

    lcdLines.forEach(line => {
        const lcdLine = document.createElement("div");
        lcdLine.textContent = line;
        lcdScreen.appendChild(lcdLine);
    });

    if (!data.engine_running && data.status === "error") {
        currentLine.textContent = "Lyrics engine error";
        nextLine.textContent = data.error || "Check the Python terminal.";
    } else if (!data.engine_running && data.status === "stale") {
        currentLine.textContent = "Lyrics engine offline";
        nextLine.textContent = "Restart the Python lyrics player.";
    }
}

async function refreshMPV() {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error("MPV status request failed");

        const data = await response.json();
        updateSong(data);
    } catch (error) {
        console.error("Could not retrieve MPV status:", error);
        updateConnection(false);
    }
}

async function refreshLyrics() {
    try {
        const response = await fetch(LYRICS_API_URL);
        if (!response.ok) throw new Error("Lyrics status request failed");

        const data = await response.json();
        updateLyrics(data);
    } catch (error) {
        console.error("Could not retrieve lyrics status:", error);
        updateLyrics({
            engine_running: false,
            status: "error",
            error: "Could not connect to the Flask lyrics API."
        });
    }
}

async function togglePlayback() {
    const playButton = document.querySelector(".play-button");
    const controlNote = document.querySelector(".control-note");

    playButton.disabled = true;
    controlNote.textContent = "Sending command to MPV...";

    try {
        const response = await fetch(TOGGLE_URL, {
            method: "POST"
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Playback command failed");
        }

        await refreshMPV();
    } catch (error) {
        console.error("Playback control error:", error);
        controlNote.textContent = "Could not control MPV. Check the connection.";
        await refreshMPV();
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const playButton = document.querySelector(".play-button");

    playButton.addEventListener("click", togglePlayback);

    refreshMPV();
    refreshLyrics();

    setInterval(refreshMPV, 1000);
    setInterval(refreshLyrics, 500);
});

