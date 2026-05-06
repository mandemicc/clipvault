# YT Downloader — Setup & Usage Guide

A clean, modern desktop app to download YouTube videos and audio.
Built with Python + PyQt6 + yt-dlp.

---

## 📁 Project Structure

```
ytdl-app/
│
├── main.py                  ← Run this to start the app
├── requirements.txt
├── settings.json            ← Auto-created on first run
│
├── app/
│   ├── __init__.py
│   ├── config.py            ← Colors, paths, settings store
│   ├── downloader.py        ← yt-dlp subprocess wrapper (QThread)
│   └── ui.py                ← All PyQt6 UI code
│
├── bin/                     ← ★ Place your executables here ★
│   ├── yt-dlp.exe
│   ├── ffmpeg.exe
│   └── ffprobe.exe
│
└── assets/
    └── icon.png             ← (Optional) window icon
```

---

## ⚙️ Requirements

### Python
- Python 3.11+ recommended (3.10+ minimum)
- Download: https://www.python.org/downloads/

### Python packages
```bash
pip install PyQt6
```
Or using the requirements file:
```bash
pip install -r requirements.txt
```

---

## 🔧 Installing Executables

### yt-dlp
Download the latest `yt-dlp.exe` from:
https://github.com/yt-dlp/yt-dlp/releases/latest

Place it at: `bin/yt-dlp.exe`

### ffmpeg + ffprobe
Download a Windows build from:
https://www.gyan.dev/ffmpeg/builds/
(grab the "release essentials" zip)

Extract and copy:
- `ffmpeg.exe`  →  `bin/ffmpeg.exe`
- `ffprobe.exe` →  `bin/ffprobe.exe`

---

## ▶️ Running the App

```bash
cd ytdl-app
python main.py
```

Or double-click `main.py` if Python is associated with `.py` files.

---

## 🎯 Features

| Feature | Details |
|---------|---------|
| Video download | MP4, WebM, MKV |
| Audio extraction | MP3, AAC, FLAC |
| Quality selection | Best / 4K / 1080p / 720p / 480p / 360p / Worst |
| Playlist support | Full playlist download via `--yes-playlist` |
| Metadata fetch | Title, uploader, duration before downloading |
| Progress bar | Real-time percentage, speed, ETA |
| Cancel button | Gracefully kills yt-dlp subprocess |
| Drag & drop | Drop a YouTube URL into the input field |
| Persistent settings | Last folder, format, quality saved to settings.json |
| Filename template | yt-dlp output template (e.g. `%(title)s.%(ext)s`) |
| Log panel | Scrollable log of all yt-dlp output |

---

## 🖌️ UI Theme

- Dark navy (#0f172a) background
- Blue accent (#3b82f6) for primary actions
- Green success / Red error indicators
- Rounded cards with subtle shadows
- Monospace log panel

---

## 💡 Tips

- **Playlist URLs**: Just paste the playlist URL — all videos will download.
- **Audio only**: Select MP3, AAC, or FLAC — quality selector is hidden (always best).
- **Filename template variables**:
  - `%(title)s` — video title
  - `%(uploader)s` — channel name
  - `%(id)s` — video ID
  - `%(upload_date)s` — date (YYYYMMDD)
  - `%(ext)s` — file extension (required)
- **Settings** are saved automatically to `settings.json` in the project root.

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `yt-dlp.exe not found` | Place `yt-dlp.exe` in the `bin/` folder |
| `ffmpeg not found` error | Place `ffmpeg.exe` and `ffprobe.exe` in `bin/` |
| No module named PyQt6 | Run `pip install PyQt6` |
| Download fails | Update yt-dlp: download latest from GitHub |
| Video unavailable | Some videos are region/age locked |

---

## 📦 Packaging (optional)

To create a standalone `.exe` with PyInstaller:
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "YTDownloader" main.py
```
Then copy the `bin/` folder next to the generated `.exe`.
