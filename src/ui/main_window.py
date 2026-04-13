import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QComboBox, QFileDialog,
    QStatusBar, QApplication, QMessageBox, QSplitter,
)
from PySide6.QtCore import Qt, QTimer, QMimeData
from PySide6.QtGui import QDragEnterEvent, QDropEvent

from core.audio_recorder import AudioRecorder
from core.transcriber import Transcriber
from core.structurer import Structurer
from core.template_manager import TemplateManager
from config.settings import load_settings, save_settings
from ui.settings_dialog import SettingsDialog

SUPPORTED_AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac"}
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "..", "config", "templates")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice to Prompt")
        self.setMinimumSize(700, 600)
        self.setAcceptDrops(True)

        self._settings = load_settings()

        # Core components
        self._recorder = AudioRecorder(self)
        self._transcriber = Transcriber(self)
        self._structurer = Structurer(self)
        self._template_manager = TemplateManager(os.path.abspath(TEMPLATES_DIR))

        self._apply_settings()

        # Recording timer
        self._record_seconds = 0
        self._record_timer = QTimer(self)
        self._record_timer.setInterval(1000)
        self._record_timer.timeout.connect(self._update_record_timer)

        self._setup_ui()
        self._connect_signals()

    def _apply_settings(self):
        self._transcriber.model_name = self._settings.get("whisper_model", "tiny")
        self._transcriber.language = self._settings.get("language", "zh")
        self._structurer.base_url = self._settings.get("ollama_url", "http://localhost:11434")
        self._structurer.model = self._settings.get("ollama_model", "qwen3.5:9b")

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # -- Control area --
        control_layout = QHBoxLayout()

        self._device_combo = QComboBox()
        self._device_combo.setMinimumWidth(200)
        self._refresh_devices()
        control_layout.addWidget(QLabel("Mic:"))
        control_layout.addWidget(self._device_combo)

        self._record_btn = QPushButton("Start Recording")
        self._record_btn.setMinimumHeight(36)
        self._record_btn.clicked.connect(self._toggle_recording)
        control_layout.addWidget(self._record_btn)

        self._record_timer_label = QLabel("")
        control_layout.addWidget(self._record_timer_label)

        self._import_btn = QPushButton("Import Audio")
        self._import_btn.setMinimumHeight(36)
        self._import_btn.clicked.connect(self._import_audio)
        control_layout.addWidget(self._import_btn)

        control_layout.addStretch()

        self._settings_btn = QPushButton("Settings")
        self._settings_btn.clicked.connect(self._open_settings)
        control_layout.addWidget(self._settings_btn)

        main_layout.addLayout(control_layout)

        # -- Text areas with splitter --
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Raw transcription
        raw_container = QWidget()
        raw_layout = QVBoxLayout(raw_container)
        raw_layout.setContentsMargins(0, 0, 0, 0)
        raw_layout.addWidget(QLabel("Raw Transcription:"))
        self._raw_text = QTextEdit()
        self._raw_text.setPlaceholderText("Transcribed text will appear here...")
        raw_layout.addWidget(self._raw_text)
        splitter.addWidget(raw_container)

        # Structured output
        out_container = QWidget()
        out_layout = QVBoxLayout(out_container)
        out_layout.setContentsMargins(0, 0, 0, 0)
        out_layout.addWidget(QLabel("Structured Prompt:"))
        self._output_text = QTextEdit()
        self._output_text.setPlaceholderText("Structured prompt will appear here...")
        out_layout.addWidget(self._output_text)

        copy_layout = QHBoxLayout()
        copy_layout.addStretch()
        self._copy_btn = QPushButton("Copy to Clipboard")
        self._copy_btn.clicked.connect(self._copy_to_clipboard)
        copy_layout.addWidget(self._copy_btn)

        self._restructure_btn = QPushButton("Re-structure")
        self._restructure_btn.setToolTip("Re-run LLM structuring on the raw text")
        self._restructure_btn.clicked.connect(self._restructure)
        copy_layout.addWidget(self._restructure_btn)

        out_layout.addLayout(copy_layout)
        splitter.addWidget(out_container)

        main_layout.addWidget(splitter)

        # Status bar
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("Ready")

    def _connect_signals(self):
        # Recorder
        self._recorder.recording_started.connect(
            lambda: self._set_status("Recording...")
        )
        self._recorder.recording_stopped.connect(self._on_recording_stopped)
        self._recorder.error_occurred.connect(self._on_error)

        # Transcriber
        self._transcriber.transcription_finished.connect(self._on_transcription_done)
        self._transcriber.transcription_error.connect(self._on_error)
        self._transcriber.transcription_progress.connect(self._set_status)

        # Structurer
        self._structurer.structuring_token.connect(self._on_structure_token)
        self._structurer.structuring_finished.connect(self._on_structuring_done)
        self._structurer.structuring_error.connect(self._on_error)
        self._structurer.structuring_progress.connect(self._set_status)

    def _refresh_devices(self):
        self._device_combo.clear()
        self._device_combo.addItem("System Default", None)
        for idx, name in AudioRecorder.list_devices():
            self._device_combo.addItem(name, idx)

    def _toggle_recording(self):
        if self._recorder.is_recording:
            self._recorder.stop()
            self._record_timer.stop()
            self._record_btn.setText("Start Recording")
            self._import_btn.setEnabled(True)
            self._record_timer_label.setText("")
        else:
            device = self._device_combo.currentData()
            self._recorder.device = device
            self._recorder.start()
            self._record_seconds = 0
            self._record_timer.start()
            self._record_btn.setText("Stop Recording")
            self._import_btn.setEnabled(False)

    def _update_record_timer(self):
        self._record_seconds += 1
        mins = self._record_seconds // 60
        secs = self._record_seconds % 60
        self._record_timer_label.setText(f"{mins:02d}:{secs:02d}")

    def _import_audio(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio File",
            "",
            "Audio Files (*.wav *.mp3 *.m4a *.flac);;All Files (*)",
        )
        if path:
            self._process_audio_file(path)

    def _process_audio_file(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_AUDIO_EXTS:
            QMessageBox.warning(
                self,
                "Unsupported Format",
                f"Unsupported file format: {ext}\n\nSupported: WAV, MP3, M4A, FLAC",
            )
            return
        self._set_status("Transcribing...")
        self._set_controls_enabled(False)
        self._transcriber.transcribe(path)

    def _on_recording_stopped(self, wav_path):
        self._set_status("Transcribing...")
        self._set_controls_enabled(False)
        self._transcriber.transcribe(wav_path)

    def _on_transcription_done(self, text):
        self._raw_text.setPlainText(text)
        self._set_status("Structuring...")
        template = self._template_manager.load_template(
            self._settings.get("template", "default")
        )
        self._output_text.clear()
        self._structurer.structure(text, template)

    def _on_structure_token(self, token):
        cursor = self._output_text.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(token)
        self._output_text.setTextCursor(cursor)

    def _on_structuring_done(self, full_text):
        self._set_status("Done")
        self._set_controls_enabled(True)

    def _restructure(self):
        text = self._raw_text.toPlainText().strip()
        if not text:
            QMessageBox.information(self, "No Text", "No raw transcription to restructure.")
            return
        self._set_status("Structuring...")
        self._set_controls_enabled(False)
        template = self._template_manager.load_template(
            self._settings.get("template", "default")
        )
        self._output_text.clear()
        self._structurer.structure(text, template)

    def _copy_to_clipboard(self):
        text = self._output_text.toPlainText()
        if not text.strip():
            self._set_status("Nothing to copy")
            return
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        self._set_status("Copied to clipboard!")

    def _open_settings(self):
        dlg = SettingsDialog(self._settings, self._template_manager, self)
        dlg.settings_changed.connect(self._on_settings_changed)
        dlg.exec()

    def _on_settings_changed(self, new_settings):
        self._settings = new_settings
        save_settings(new_settings)
        self._apply_settings()
        self._set_status("Settings saved")

    def _on_error(self, message):
        self._set_status(f"Error: {message}")
        self._set_controls_enabled(True)
        QMessageBox.critical(self, "Error", message)

    def _set_status(self, message):
        self._status_bar.showMessage(message)

    def _set_controls_enabled(self, enabled):
        self._record_btn.setEnabled(enabled)
        self._import_btn.setEnabled(enabled)

    # -- Drag and drop --
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    ext = os.path.splitext(url.toLocalFile())[1].lower()
                    if ext in SUPPORTED_AUDIO_EXTS:
                        event.acceptProposedAction()
                        return

    def dropEvent(self, event: QDropEvent):
        for url in event.mimeData().urls():
            if url.isLocalFile():
                path = url.toLocalFile()
                ext = os.path.splitext(path)[1].lower()
                if ext in SUPPORTED_AUDIO_EXTS:
                    self._process_audio_file(path)
                    return
