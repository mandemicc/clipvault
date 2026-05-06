"""
downloader.py
-------------
Wraps yt-dlp.exe via subprocess.  Runs in a QThread and emits Qt signals
so the UI can react without blocking the event loop.
"""

import os
import re
import subprocess
import threading
from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal

from app.config import YTDLP_EXE, FFMPEG_EXE, FFPROBE_EXE, settings


# ── Regex helpers ─────────────────────────────────────────────────────────────
_RE_PROGRESS = re.compile(
    r"\[download\]\s+(\d+\.?\d*)%\s+of\s+~?\s*([\d.]+\w+)\s+at\s+([\d.]+\w+/s)\s+ETA\s+(\S+)"
)
_RE_DEST = re.compile(r"\[(?:download|ffmpeg|ExtractAudio)\].*?Destination:\s+(.+)")
_RE_MERGE = re.compile(r"\[Merger\] Merging formats into \"(.+?)\"")
_RE_ALREADY = re.compile(r"\[download\] (.+) has already been downloaded")


def _build_format_selector(fmt: str, quality: str) -> str:
    """Construct yt-dlp -f format string from UI selections."""
    audio_only = fmt in ("mp3", "aac", "flac")

    if audio_only:
        return "bestaudio/best"

    if quality == "best":
        return "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
    elif quality == "worst":
        return "worstvideo+worstaudio/worst"
    else:
        # Prefer exact height; fall back gracefully
        h = quality  # e.g. "1080"
        return (
            f"bestvideo[height<={h}][ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={h}]+bestaudio/"
            f"best[height<={h}]/best"
        )


class DownloadWorker(QThread):
    """
    Runs a single yt-dlp download in a background thread.

    Signals
    -------
    progress(float)          – 0–100 percentage
    speed(str)               – e.g. "3.4MiB/s"
    eta(str)                 – e.g. "00:42"
    status(str)              – human-readable status message
    file_started(str)        – filename that started downloading
    finished(bool, str)      – (success, message)
    """

    progress    = pyqtSignal(float)
    speed       = pyqtSignal(str)
    eta         = pyqtSignal(str)
    status      = pyqtSignal(str)
    file_started = pyqtSignal(str)
    finished    = pyqtSignal(bool, str)

    def __init__(
        self,
        url: str,
        output_folder: str,
        fmt: str,
        quality: str,
        filename_template: str,
        parent=None,
    ):
        super().__init__(parent)
        self.url               = url
        self.output_folder     = output_folder
        self.fmt               = fmt
        self.quality           = quality
        self.filename_template = filename_template
        self._cancel_event     = threading.Event()
        self._proc: Optional[subprocess.Popen] = None

    # ── Public API ────────────────────────────────────────────────────────────
    def cancel(self):
        self._cancel_event.set()
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass

    # ── Thread entry point ────────────────────────────────────────────────────
    def run(self):
        if not os.path.isfile(YTDLP_EXE):
            self.finished.emit(
                False,
                f"yt-dlp.exe not found.\nExpected: {YTDLP_EXE}"
            )
            return

        cmd = self._build_command()
        self.status.emit("Starting download…")

        try:
            self._proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )

            for line in self._proc.stdout:
                if self._cancel_event.is_set():
                    break
                self._parse_line(line.rstrip())

            self._proc.wait()

            if self._cancel_event.is_set():
                self.finished.emit(False, "Download cancelled.")
            elif self._proc.returncode == 0:
                self.progress.emit(100.0)
                self.finished.emit(True, "Download complete!")
            else:
                self.finished.emit(
                    False,
                    f"yt-dlp exited with code {self._proc.returncode}.\n"
                    "Check the URL or your network connection."
                )

        except FileNotFoundError:
            self.finished.emit(False, f"Cannot execute yt-dlp:\n{YTDLP_EXE}")
        except Exception as exc:
            self.finished.emit(False, f"Unexpected error:\n{exc}")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _build_command(self) -> list[str]:
        fmt_selector = _build_format_selector(self.fmt, self.quality)
        audio_only   = self.fmt in ("mp3", "aac", "flac")
        output_tmpl  = os.path.join(self.output_folder, self.filename_template)

        cmd = [
            YTDLP_EXE,
            "--ffmpeg-location", os.path.dirname(FFMPEG_EXE),
            "--newline",          # one progress line per stdout line
            "--progress",
            "--no-colors",
            "-f", fmt_selector,
            "-o", output_tmpl,
            "--embed-thumbnail",
            "--add-metadata",
        ]

        if audio_only:
            cmd += [
                "-x",
                "--audio-format", self.fmt,
                "--audio-quality", "0",  # best VBR
            ]
        else:
            cmd += ["--merge-output-format", self.fmt]

        # Playlist support – download all items if URL is a playlist
        cmd += ["--yes-playlist"]

        cmd.append(self.url)
        return cmd

    def _parse_line(self, line: str):
        """Dispatch a raw yt-dlp output line to the right signal."""
        # Progress percentage + speed + ETA
        m = _RE_PROGRESS.search(line)
        if m:
            pct, size, spd, eta_str = m.groups()
            self.progress.emit(float(pct))
            self.speed.emit(spd)
            self.eta.emit(eta_str)
            self.status.emit(f"Downloading… {pct}%  •  {spd}  •  ETA {eta_str}")
            return

        # Destination file announced
        m = _RE_DEST.search(line)
        if m:
            fname = os.path.basename(m.group(1))
            self.file_started.emit(fname)
            self.status.emit(f"Saving: {fname}")
            return

        # Merge step
        m = _RE_MERGE.search(line)
        if m:
            fname = os.path.basename(m.group(1))
            self.status.emit(f"Merging: {fname}")
            return

        # Already downloaded
        m = _RE_ALREADY.search(line)
        if m:
            self.status.emit(f"Already downloaded: {os.path.basename(m.group(1))}")
            return

        # Playlist / generic info lines
        if line.startswith("[youtube]") or line.startswith("[info]"):
            self.status.emit(line[:120])
        elif "[ExtractAudio]" in line:
            self.status.emit("Extracting audio…")
        elif "[ffmpeg]" in line:
            self.status.emit("Post-processing with ffmpeg…")
        elif "ERROR" in line.upper():
            self.status.emit(f"⚠ {line[:120]}")


# ── Utility: fetch playlist/video metadata (no download) ─────────────────────
class MetadataWorker(QThread):
    """
    Quick --dump-json probe to get title & playlist count before downloading.
    """
    ready   = pyqtSignal(dict)
    error   = pyqtSignal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self.url = url

    def run(self):
        if not os.path.isfile(YTDLP_EXE):
            self.error.emit("yt-dlp.exe not found.")
            return
        try:
            result = subprocess.run(
                [YTDLP_EXE, "--dump-single-json", "--no-playlist",
                 "--no-warnings", self.url],
                capture_output=True, text=True, timeout=20,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            import json
            data = json.loads(result.stdout)
            self.ready.emit({
                "title":    data.get("title", "Unknown"),
                "uploader": data.get("uploader", ""),
                "duration": data.get("duration", 0),
                "thumbnail":data.get("thumbnail", ""),
                "is_live":  data.get("is_live", False),
                "playlist": "_type" in data and data["_type"] == "playlist",
            })
        except Exception as exc:
            self.error.emit(str(exc))
