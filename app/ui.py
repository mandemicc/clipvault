"""
ui.py
-----
Main application window and all UI components.
Built with PyQt6, fully dark-themed, drag-and-drop URL support.
"""

import os
import re
import time
from typing import Optional

from PyQt6.QtCore import (
    Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve,
    QPoint, QRect, pyqtSignal, QUrl,
)
from PyQt6.QtGui import (
    QFont, QIcon, QPixmap, QPainter, QColor, QBrush,
    QPen, QLinearGradient, QPalette, QFontDatabase,
    QCursor, QDragEnterEvent, QDropEvent,
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QProgressBar,
    QFileDialog, QFrame, QSizePolicy, QScrollArea, QTextEdit,
    QGraphicsDropShadowEffect, QSpacerItem,
)

from app.config import COLORS, QUALITY_OPTIONS, FORMAT_OPTIONS, settings, ROOT_DIR
from app.downloader import DownloadWorker, MetadataWorker


# ═══════════════════════════════════════════════════════════════════════════
#  QSS Stylesheet
# ═══════════════════════════════════════════════════════════════════════════

QSS = f"""
/* ── Global ─────────────────────────────────────────────── */
QWidget {{
    background-color: {COLORS['bg_primary']};
    color: {COLORS['text_primary']};
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    selection-background-color: {COLORS['accent']};
}}

QMainWindow {{
    background-color: {COLORS['bg_primary']};
}}

/* ── Cards / panels ──────────────────────────────────────── */
#card {{
    background-color: {COLORS['bg_secondary']};
    border-radius: 12px;
    border: 1px solid {COLORS['border']};
}}

#card_inner {{
    background-color: {COLORS['bg_tertiary']};
    border-radius: 8px;
    border: 1px solid {COLORS['border']};
}}

/* ── Labels — transparent background on all ──────────────── */
QLabel {{
    background-color: transparent;
    border: none;
}}

#title_label {{
    font-size: 22px;
    font-weight: 700;
    color: {COLORS['text_primary']};
    letter-spacing: 0.5px;
}}

#subtitle_label {{
    font-size: 12px;
    color: {COLORS['text_secondary']};
}}

#section_label {{
    font-size: 11px;
    font-weight: 600;
    color: {COLORS['text_secondary']};
    letter-spacing: 1px;
}}

#status_label {{
    font-size: 12px;
    color: {COLORS['text_secondary']};
    padding: 4px 0;
}}

#error_label {{
    font-size: 12px;
    color: {COLORS['error']};
    padding: 4px 0;
}}

#success_label {{
    font-size: 12px;
    color: {COLORS['success']};
    padding: 4px 0;
}}

#video_title_label {{
    font-size: 13px;
    font-weight: 600;
    color: {COLORS['text_primary']};
}}

#video_meta_label {{
    font-size: 11px;
    color: {COLORS['text_secondary']};
}}

/* ── Input fields ────────────────────────────────────────── */
QLineEdit {{
    background-color: {COLORS['bg_primary']};
    border: 1.5px solid {COLORS['border']};
    border-radius: 8px;
    padding: 10px 14px;
    color: {COLORS['text_primary']};
    font-size: 13px;
    selection-background-color: {COLORS['accent']};
}}

QLineEdit:focus {{
    border-color: {COLORS['border_focus']};
    background-color: #0d1e38;
}}

QLineEdit:hover {{
    border-color: #4b6280;
}}

QLineEdit::placeholder {{
    color: {COLORS['text_muted']};
}}

/* ── Combo boxes ─────────────────────────────────────────── */
QComboBox {{
    background-color: {COLORS['bg_primary']};
    border: 1.5px solid {COLORS['border']};
    border-radius: 8px;
    padding: 9px 14px;
    color: {COLORS['text_primary']};
    font-size: 13px;
    min-width: 160px;
}}

QComboBox:hover {{
    border-color: #4b6280;
}}

QComboBox:focus {{
    border-color: {COLORS['border_focus']};
}}

QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 32px;
    border-left: 1px solid {COLORS['border']};
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background-color: transparent;
}}

QComboBox::down-arrow {{
    image: none;
    border-style: solid;
    border-width: 4px 4px 0 4px;
    border-color: {COLORS['text_secondary']} transparent transparent transparent;
    width: 0;
    height: 0;
    margin-right: 6px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_secondary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 4px;
    selection-background-color: {COLORS['accent']};
    outline: none;
}}

QComboBox QAbstractItemView::item {{
    padding: 8px 12px;
    border-radius: 6px;
    min-height: 28px;
}}

/* ── Buttons ─────────────────────────────────────────────── */
#btn_primary {{
    background-color: {COLORS['accent']};
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 12px 28px;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.3px;
}}

#btn_primary:hover {{
    background-color: {COLORS['accent_hover']};
}}

#btn_primary:pressed {{
    background-color: {COLORS['accent_light']};
}}

#btn_primary:disabled {{
    background-color: {COLORS['text_muted']};
    color: {COLORS['text_secondary']};
}}

#btn_secondary {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['text_primary']};
    border: 1.5px solid {COLORS['border']};
    border-radius: 9px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
}}

#btn_secondary:hover {{
    background-color: #2d3f55;
    border-color: #4b6280;
}}

#btn_secondary:pressed {{
    background-color: {COLORS['bg_secondary']};
}}

#btn_cancel {{
    background-color: transparent;
    color: {COLORS['error']};
    border: 1.5px solid {COLORS['error']};
    border-radius: 9px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
}}

#btn_cancel:hover {{
    background-color: rgba(239, 68, 68, 0.12);
}}

#btn_cancel:pressed {{
    background-color: rgba(239, 68, 68, 0.2);
}}

#btn_icon {{
    background-color: {COLORS['bg_primary']};
    border: 1.5px solid {COLORS['border']};
    border-radius: 8px;
    padding: 9px;
    min-width: 40px;
    max-width: 40px;
}}

#btn_icon:hover {{
    background-color: {COLORS['bg_tertiary']};
    border-color: #4b6280;
}}

/* ── Progress bar ────────────────────────────────────────── */
QProgressBar {{
    background-color: {COLORS['bg_primary']};
    border: none;
    border-radius: 6px;
    height: 10px;
    text-align: center;
}}

QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #2563eb, stop:1 {COLORS['accent']});
    border-radius: 6px;
}}

/* ── Log view ────────────────────────────────────────────── */
QTextEdit {{
    background-color: {COLORS['bg_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 12px;
    color: {COLORS['text_secondary']};
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 11px;
    line-height: 1.4;
}}

/* ── Scroll bars ─────────────────────────────────────────── */
QScrollBar:vertical {{
    background: {COLORS['bg_primary']};
    width: 8px;
    border-radius: 4px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {COLORS['scrollbar']};
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: #2a5080;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: {COLORS['bg_primary']};
    height: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:horizontal {{
    background: {COLORS['scrollbar']};
    border-radius: 4px;
    min-width: 24px;
}}

QScrollBar::handle:horizontal:hover {{
    background: #2a5080;
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ── Separator ───────────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    color: {COLORS['border']};
}}

/* ── Tooltip ─────────────────────────────────────────────── */
QToolTip {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}
"""

# Dropdown popup view — applied directly to .view() to guarantee opaque bg on Windows
DROPDOWN_VIEW_QSS = """
    QAbstractItemView {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 4px;
        outline: none;
        color: #e2e8f0;
    }
    QAbstractItemView::item {
        padding: 8px 12px;
        border-radius: 6px;
        min-height: 28px;
        background-color: transparent;
        color: #e2e8f0;
    }
    QAbstractItemView::item:selected,
    QAbstractItemView::item:hover {
        background-color: #3b82f6;
        color: #ffffff;
    }
"""


# ═══════════════════════════════════════════════════════════════════════════
#  Helper widgets
# ═══════════════════════════════════════════════════════════════════════════

def make_separator() -> QFrame:
    sep = QFrame()
    sep.setFrameShape(QFrame.Shape.HLine)
    sep.setFixedHeight(1)
    return sep


def add_shadow(widget: QWidget, blur: int = 20, opacity: int = 80):
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, 4)
    shadow.setColor(QColor(0, 0, 0, opacity))
    widget.setGraphicsEffect(shadow)


class UrlLineEdit(QLineEdit):
    """URL input with drag-and-drop support and inline validation icon."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setPlaceholderText(
            "Paste a YouTube URL here  •  or drag & drop"
        )
        self.setMinimumHeight(48)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            url = event.mimeData().urls()[0].toString()
            self.setText(url)
        elif event.mimeData().hasText():
            self.setText(event.mimeData().text().strip())
        event.acceptProposedAction()


class PulsingDot(QWidget):
    """Animated status dot (idle / downloading / done / error)."""

    COLORS = {
        "idle":        QColor(COLORS["text_muted"]),
        "loading":     QColor(COLORS["accent"]),
        "downloading": QColor(COLORS["accent"]),
        "success":     QColor(COLORS["success"]),
        "error":       QColor(COLORS["error"]),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(12, 12)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._state = "idle"
        self._alpha = 255
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._direction = -6

    def setState(self, state: str):
        self._state = state
        if state in ("downloading", "loading"):
            self._timer.start(30)
        else:
            self._timer.stop()
            self._alpha = 255
            self.update()

    def _tick(self):
        self._alpha += self._direction
        if self._alpha <= 80 or self._alpha >= 255:
            self._direction *= -1
        self._alpha = max(80, min(255, self._alpha))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(self.COLORS.get(self._state, self.COLORS["idle"]))
        color.setAlpha(self._alpha)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(1, 1, 10, 10)


# ═══════════════════════════════════════════════════════════════════════════
#  Main Window
# ═══════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YT Downloader")
        self.setMinimumSize(700, 760)
        self.resize(780, 860)

        self._worker: Optional[DownloadWorker] = None
        self._meta_worker: Optional[MetadataWorker] = None
        self._start_time: Optional[float] = None

        self._build_ui()
        self._restore_geometry()

    # ── UI Construction ───────────────────────────────────────────────────
    def _build_ui(self):
        self.setStyleSheet(QSS)

        central = QWidget()
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(16)

        # Header — always visible, never scrolls
        outer.addWidget(self._make_header())

        # Scrollable card area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        scroll_contents = QWidget()
        scroll_contents.setStyleSheet("background-color: transparent;")
        cards_layout = QVBoxLayout(scroll_contents)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(16)

        cards_layout.addWidget(self._make_url_card())
        cards_layout.addWidget(self._make_options_card())
        cards_layout.addWidget(self._make_folder_card())
        cards_layout.addWidget(self._make_progress_card())
        cards_layout.addStretch(1)

        scroll.setWidget(scroll_contents)
        outer.addWidget(scroll, stretch=2)

        # Action buttons — always visible
        outer.addLayout(self._make_action_row())

        # Log — expands with window height
        outer.addWidget(self._make_log_card(), stretch=1)

    def _make_header(self) -> QWidget:
        w = QWidget()
        hl = QHBoxLayout(w)
        hl.setContentsMargins(0, 0, 0, 0)

        # Logo dot
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {COLORS['accent']}; font-size: 18px;")
        hl.addWidget(dot)

        title = QLabel("YT Downloader")
        title.setObjectName("title_label")
        hl.addWidget(title)

        sub = QLabel("Powered by yt-dlp + ffmpeg")
        sub.setObjectName("subtitle_label")
        sub.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        hl.addStretch()
        hl.addWidget(sub)

        return w

    def _make_url_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        add_shadow(card)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 16, 20, 16)
        vl.setSpacing(10)

        lbl = QLabel("VIDEO URL")
        lbl.setObjectName("section_label")
        vl.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(8)

        self.url_input = UrlLineEdit()
        self.url_input.textChanged.connect(self._on_url_changed)
        row.addWidget(self.url_input)

        self.btn_probe = QPushButton("Fetch Info")
        self.btn_probe.setObjectName("btn_secondary")
        self.btn_probe.setFixedHeight(48)
        self.btn_probe.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_probe.clicked.connect(self._fetch_metadata)
        row.addWidget(self.btn_probe)

        vl.addLayout(row)

        # Video info strip (hidden until fetched)
        self.info_frame = QFrame()
        self.info_frame.setObjectName("card_inner")
        info_hl = QHBoxLayout(self.info_frame)
        info_hl.setContentsMargins(12, 10, 12, 10)
        info_hl.setSpacing(12)

        self._dot = PulsingDot()
        info_hl.addWidget(self._dot)

        info_vl = QVBoxLayout()
        info_vl.setSpacing(2)
        self.lbl_video_title = QLabel("—")
        self.lbl_video_title.setObjectName("video_title_label")
        self.lbl_video_meta = QLabel("")
        self.lbl_video_meta.setObjectName("video_meta_label")
        info_vl.addWidget(self.lbl_video_title)
        info_vl.addWidget(self.lbl_video_meta)
        info_hl.addLayout(info_vl)
        info_hl.addStretch()

        vl.addWidget(self.info_frame)

        return card

    def _make_options_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        add_shadow(card)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 16, 20, 16)
        vl.setSpacing(12)

        lbl = QLabel("DOWNLOAD OPTIONS")
        lbl.setObjectName("section_label")
        vl.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(16)

        # Format
        fmt_col = QVBoxLayout()
        fmt_col.setSpacing(6)
        fmt_col.addWidget(self._small_label("Format"))
        self.combo_format = QComboBox()
        self.combo_format.view().setStyleSheet(DROPDOWN_VIEW_QSS)
        for display, val in FORMAT_OPTIONS:
            self.combo_format.addItem(display, val)
        # Restore saved
        saved_fmt = settings.get("output_format", "mp4")
        for i in range(self.combo_format.count()):
            if self.combo_format.itemData(i) == saved_fmt:
                self.combo_format.setCurrentIndex(i)
                break
        self.combo_format.currentIndexChanged.connect(self._on_format_changed)
        fmt_col.addWidget(self.combo_format)
        row.addLayout(fmt_col)

        # Quality
        qual_col = QVBoxLayout()
        qual_col.setSpacing(6)
        self.lbl_quality_header = self._small_label("Quality")
        qual_col.addWidget(self.lbl_quality_header)
        self.combo_quality = QComboBox()
        self.combo_quality.view().setStyleSheet(DROPDOWN_VIEW_QSS)
        for display, val in QUALITY_OPTIONS:
            self.combo_quality.addItem(display, val)
        saved_q = settings.get("quality", "best")
        for i in range(self.combo_quality.count()):
            if self.combo_quality.itemData(i) == saved_q:
                self.combo_quality.setCurrentIndex(i)
                break
        self.combo_quality.currentIndexChanged.connect(self._on_quality_changed)
        qual_col.addWidget(self.combo_quality)
        row.addLayout(qual_col)
        # Apply initial state in case saved format is audio
        _init_audio = settings.get("output_format", "mp4") in ("mp3", "aac", "flac")
        if _init_audio:
            self.combo_quality.setEnabled(False)
            self.combo_quality.setToolTip("Quality is automatic for audio formats")
            self.lbl_quality_header.setText("QUALITY  (auto)")

        # Filename template
        fn_col = QVBoxLayout()
        fn_col.setSpacing(6)
        fn_col.addWidget(self._small_label("Filename template"))
        self.input_template = QLineEdit()
        self.input_template.setText(settings.get("filename_template", "%(title)s.%(ext)s"))
        self.input_template.setToolTip(
            "yt-dlp output template.\n"
            "Variables: %(title)s  %(id)s  %(uploader)s  %(ext)s\n"
            "Example: %(uploader)s - %(title)s.%(ext)s"
        )
        self.input_template.textChanged.connect(
            lambda t: settings.set("filename_template", t)
        )
        fn_col.addWidget(self.input_template)
        row.addLayout(fn_col, stretch=2)

        vl.addLayout(row)
        return card

    def _make_folder_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        add_shadow(card)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 16, 20, 16)
        vl.setSpacing(10)

        lbl = QLabel("OUTPUT FOLDER")
        lbl.setObjectName("section_label")
        vl.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(8)

        self.input_folder = QLineEdit()
        self.input_folder.setReadOnly(True)
        self.input_folder.setText(settings.get("download_folder", ROOT_DIR))
        self.input_folder.setMinimumHeight(42)
        row.addWidget(self.input_folder)

        btn_browse = QPushButton("Browse…")
        btn_browse.setObjectName("btn_secondary")
        btn_browse.setFixedHeight(42)
        btn_browse.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_browse.clicked.connect(self._choose_folder)
        row.addWidget(btn_browse)

        btn_open = QPushButton("Open")
        btn_open.setObjectName("btn_secondary")
        btn_open.setFixedHeight(42)
        btn_open.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_open.clicked.connect(self._open_folder)
        row.addWidget(btn_open)

        vl.addLayout(row)
        return card

    def _make_progress_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        add_shadow(card)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 16, 20, 20)
        vl.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.addWidget(self._small_label("PROGRESS"))
        top_row.addStretch()
        self.lbl_pct = QLabel("0%")
        self.lbl_pct.setObjectName("section_label")
        top_row.addWidget(self.lbl_pct)
        vl.addLayout(top_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(12)
        self.progress_bar.setTextVisible(False)
        vl.addWidget(self.progress_bar)

        stats_row = QHBoxLayout()
        self.lbl_status = QLabel("Ready.")
        self.lbl_status.setObjectName("status_label")
        stats_row.addWidget(self.lbl_status)
        stats_row.addStretch()
        self.lbl_speed = QLabel("")
        self.lbl_speed.setObjectName("video_meta_label")
        stats_row.addWidget(self.lbl_speed)
        self.lbl_eta = QLabel("")
        self.lbl_eta.setObjectName("video_meta_label")
        self.lbl_eta.setContentsMargins(12, 0, 0, 0)
        stats_row.addWidget(self.lbl_eta)
        vl.addLayout(stats_row)

        return card

    def _make_action_row(self) -> QHBoxLayout:
        hl = QHBoxLayout()
        hl.setSpacing(12)

        self.btn_download = QPushButton("  ⬇  Download")
        self.btn_download.setObjectName("btn_primary")
        self.btn_download.setMinimumHeight(50)
        self.btn_download.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_download.clicked.connect(self._start_download)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("btn_cancel")
        self.btn_cancel.setMinimumHeight(50)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_cancel.clicked.connect(self._cancel_download)

        hl.addWidget(self.btn_download, stretch=3)
        hl.addWidget(self.btn_cancel, stretch=1)
        return hl

    def _make_log_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("card")
        add_shadow(card)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 12, 20, 16)
        vl.setSpacing(8)

        top = QHBoxLayout()
        top.addWidget(self._small_label("LOG"))
        top.addStretch()
        btn_clear = QPushButton("Clear")
        btn_clear.setObjectName("btn_secondary")
        btn_clear.setFixedHeight(28)
        btn_clear.setFixedWidth(60)
        btn_clear.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_clear.clicked.connect(lambda: self.log_view.clear())
        top.addWidget(btn_clear)
        vl.addLayout(top)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(120)
        vl.addWidget(self.log_view)

        return card

    # ── Micro helpers ────────────────────────────────────────────────────
    @staticmethod
    def _small_label(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("section_label")
        return lbl

    def _log(self, msg: str, color: str = COLORS["text_secondary"]):
        self.log_view.setTextColor(QColor(color))
        self.log_view.append(msg)
        self.log_view.ensureCursorVisible()

    def _set_status(self, msg: str, kind: str = "normal"):
        self.lbl_status.setText(msg)
        colors = {
            "normal":  COLORS["text_secondary"],
            "success": COLORS["success"],
            "error":   COLORS["error"],
        }
        self.lbl_status.setStyleSheet(f"color: {colors.get(kind, COLORS['text_secondary'])};")

    # ── Slots ────────────────────────────────────────────────────────────
    def _on_url_changed(self, text: str):
        valid = bool(re.search(r"(youtube\.com|youtu\.be)", text))
        color = COLORS["border_focus"] if valid else COLORS["border"]
        self.url_input.setStyleSheet(
            f"QLineEdit {{ border: 1.5px solid {color}; }}"
            f"QLineEdit:focus {{ border: 1.5px solid {color}; }}"
        )
        if not valid:
            self.lbl_video_title.setText("—")
            self.lbl_video_meta.setText("")
            self._dot.setState("idle")

    def _on_format_changed(self):
        fmt = self.combo_format.currentData()
        settings.set("output_format", fmt)
        audio_only = fmt in ("mp3", "aac", "flac")
        self.combo_quality.setEnabled(not audio_only)
        if audio_only:
            self.lbl_quality_header.setText("QUALITY  (auto)")
            self.combo_quality.setToolTip("Audio formats always use the best available quality")
        else:
            self.lbl_quality_header.setText("QUALITY")
            self.combo_quality.setToolTip("")

    def _on_quality_changed(self):
        settings.set("quality", self.combo_quality.currentData())

    def _choose_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Choose Download Folder",
            self.input_folder.text()
        )
        if folder:
            self.input_folder.setText(folder)
            settings.set("download_folder", folder)

    def _open_folder(self):
        folder = self.input_folder.text()
        if os.path.isdir(folder):
            os.startfile(folder) if os.name == "nt" else \
                __import__("subprocess").Popen(["xdg-open", folder])

    def _fetch_metadata(self):
        url = self.url_input.text().strip()
        if not url:
            self._set_status("Please enter a URL first.", "error")
            return

        self._dot.setState("loading")
        self.lbl_video_title.setText("Fetching…")
        self.lbl_video_meta.setText("")
        self.btn_probe.setEnabled(False)

        self._meta_worker = MetadataWorker(url, self)
        self._meta_worker.ready.connect(self._on_metadata)
        self._meta_worker.error.connect(self._on_metadata_error)
        self._meta_worker.start()

    def _on_metadata(self, info: dict):
        self.btn_probe.setEnabled(True)
        title = info.get("title", "Unknown")
        uploader = info.get("uploader", "")
        dur = info.get("duration", 0)
        dur_str = f"{int(dur)//60}:{int(dur)%60:02d}" if dur else "live"
        self.lbl_video_title.setText(title)
        self.lbl_video_meta.setText(f"{uploader}  •  {dur_str}")
        self._dot.setState("success")
        self._log(f"[INFO] {title} — {uploader} ({dur_str})", COLORS["text_secondary"])

    def _on_metadata_error(self, msg: str):
        self.btn_probe.setEnabled(True)
        self._dot.setState("error")
        self.lbl_video_title.setText("Could not fetch info")
        self.lbl_video_meta.setText(msg[:80])
        self._log(f"[META ERROR] {msg}", COLORS["error"])

    def _start_download(self):
        url = self.url_input.text().strip()
        if not url:
            self._set_status("Please enter a YouTube URL.", "error")
            return
        if not re.search(r"(youtube\.com|youtu\.be)", url):
            self._set_status("URL doesn't look like a YouTube link.", "error")
            return

        folder = self.input_folder.text()
        if not os.path.isdir(folder):
            self._set_status("Download folder does not exist.", "error")
            return

        fmt      = self.combo_format.currentData()
        quality  = self.combo_quality.currentData()
        template = self.input_template.text().strip() or "%(title)s.%(ext)s"

        # Reset UI
        self.progress_bar.setValue(0)
        self.lbl_pct.setText("0%")
        self.lbl_speed.setText("")
        self.lbl_eta.setText("")
        self._set_status("Starting…")
        self._dot.setState("downloading")
        self.btn_download.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self._start_time = time.time()

        self._log(f"\n[DL] {url}", COLORS["accent"])
        self._log(f"     Format: {fmt}  Quality: {quality}  → {folder}", COLORS["text_muted"])

        self._worker = DownloadWorker(url, folder, fmt, quality, template, self)
        self._worker.progress.connect(self._on_progress)
        self._worker.speed.connect(lambda s: self.lbl_speed.setText(s))
        self._worker.eta.connect(lambda e: self.lbl_eta.setText(f"ETA {e}"))
        self._worker.status.connect(self._on_dl_status)
        self._worker.file_started.connect(lambda f: self._log(f"[FILE] {f}", COLORS["text_secondary"]))
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _cancel_download(self):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
        self.btn_cancel.setEnabled(False)

    def _on_progress(self, pct: float):
        self.progress_bar.setValue(int(pct))
        self.lbl_pct.setText(f"{pct:.1f}%")

    def _on_dl_status(self, msg: str):
        self._set_status(msg)
        self._log(msg, COLORS["text_muted"])

    def _on_finished(self, success: bool, message: str):
        elapsed = time.time() - (self._start_time or time.time())
        self.btn_download.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.lbl_speed.setText("")
        self.lbl_eta.setText(f"Took {elapsed:.1f}s")

        if success:
            self.progress_bar.setValue(100)
            self.lbl_pct.setText("100%")
            self._set_status(message, "success")
            self._dot.setState("success")
            self._log(f"[DONE] {message}  ({elapsed:.1f}s)", COLORS["success"])
        else:
            self._set_status(message, "error")
            self._dot.setState("error")
            self._log(f"[ERROR] {message}", COLORS["error"])

    # ── Window geometry persistence ───────────────────────────────────────
    def _restore_geometry(self):
        geom = settings.get("window_geometry")
        if geom:
            try:
                self.setGeometry(*geom)
            except Exception:
                pass

    def closeEvent(self, event):
        g = self.geometry()
        settings.set("window_geometry", [g.x(), g.y(), g.width(), g.height()])
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait(2000)
        super().closeEvent(event)
