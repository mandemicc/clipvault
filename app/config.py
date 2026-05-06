"""
config.py
---------
App-wide constants, color palette, paths, and persistent settings.
"""

import os
import json
import sys

# ── Resolve base path (works in dev + PyInstaller EXE) ───────────────────────
def get_base_path():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS  # PyInstaller temp extraction folder
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BASE_PATH = get_base_path()

# ── Executable paths ─────────────────────────────────────────────────────────
ROOT_DIR = BASE_PATH
BIN_DIR = os.path.join(BASE_PATH, "bin")

YTDLP_EXE   = os.path.join(BIN_DIR, "yt-dlp.exe")
FFMPEG_EXE  = os.path.join(BIN_DIR, "ffmpeg.exe")
FFPROBE_EXE = os.path.join(BIN_DIR, "ffprobe.exe")

# ── Settings persistence (save next to EXE / working directory) ──────────────
SETTINGS_FILE = os.path.join(os.getcwd(), "settings.json")

DEFAULT_SETTINGS = {
    "download_folder": os.getcwd(),
    "output_format":   "mp4",
    "quality":         "best",
    "filename_template": "%(title)s.%(ext)s",
    "window_geometry": None,
}

# ── Design tokens ────────────────────────────────────────────────────────────
COLORS = {
    "bg_primary":   "#0f172a",
    "bg_secondary": "#1e293b",
    "bg_tertiary":  "#263248",
    "accent":       "#3b82f6",
    "accent_hover": "#2563eb",
    "accent_light": "#1d4ed8",
    "success":      "#22c55e",
    "error":        "#ef4444",
    "warning":      "#f59e0b",
    "text_primary": "#e2e8f0",
    "text_secondary":"#94a3b8",
    "text_muted":   "#475569",
    "border":       "#334155",
    "border_focus": "#3b82f6",
    "scrollbar":    "#1e3a5f",
}

QUALITY_OPTIONS = [
    ("Best available",  "best"),
    ("4K (2160p)",      "2160"),
    ("1440p",           "1440"),
    ("1080p (Full HD)", "1080"),
    ("720p (HD)",       "720"),
    ("480p",            "480"),
    ("360p",            "360"),
    ("Worst available", "worst"),
]

FORMAT_OPTIONS = [
    ("MP4  — Video",  "mp4"),
    ("MP3  — Audio",  "mp3"),
    ("WebM — Video",  "webm"),
    ("AAC  — Audio",  "aac"),
    ("FLAC — Audio",  "flac"),
    ("MKV  — Video",  "mkv"),
]

# ── Settings system ──────────────────────────────────────────────────────────
class Settings:
    def __init__(self):
        self._data = dict(DEFAULT_SETTINGS)
        self._load()

    def _load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    self._data.update(json.load(f))
            except Exception:
                pass

    def save(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2)
        except Exception:
            pass

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value
        self.save()

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self.set(key, value)


# Singleton
settings = Settings()