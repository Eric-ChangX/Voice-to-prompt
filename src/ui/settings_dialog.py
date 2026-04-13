from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QComboBox, QLineEdit, QPushButton, QLabel, QTextEdit, QTabWidget, QWidget,
)
from PySide6.QtCore import Signal


class SettingsDialog(QDialog):
    settings_changed = Signal(dict)

    def __init__(self, settings, template_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)

        self._settings = dict(settings)
        self._template_manager = template_manager

        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # General tab
        general_tab = QWidget()
        form = QFormLayout(general_tab)

        self._whisper_model = QComboBox()
        self._whisper_model.addItems(["tiny", "base"])
        self._whisper_model.setCurrentText(settings.get("whisper_model", "tiny"))
        form.addRow("Whisper Model:", self._whisper_model)

        self._language = QComboBox()
        self._language.addItems(["zh", "en", "ja", "auto"])
        self._language.setCurrentText(settings.get("language", "zh"))
        form.addRow("Language:", self._language)

        self._ollama_url = QLineEdit(settings.get("ollama_url", "http://localhost:11434"))
        form.addRow("Ollama URL:", self._ollama_url)

        self._ollama_model = QLineEdit(settings.get("ollama_model", "qwen3.5:9b"))
        form.addRow("Ollama Model:", self._ollama_model)

        tabs.addTab(general_tab, "General")

        # Template tab
        template_tab = QWidget()
        tpl_layout = QVBoxLayout(template_tab)

        tpl_select_layout = QHBoxLayout()
        tpl_select_layout.addWidget(QLabel("Template:"))
        self._template_combo = QComboBox()
        self._template_combo.addItems(template_manager.list_templates())
        self._template_combo.setCurrentText(settings.get("template", "default"))
        self._template_combo.currentTextChanged.connect(self._on_template_selected)
        tpl_select_layout.addWidget(self._template_combo)
        tpl_layout.addLayout(tpl_select_layout)

        self._template_edit = QTextEdit()
        self._template_edit.setPlainText(
            template_manager.load_template(settings.get("template", "default"))
        )
        tpl_layout.addWidget(self._template_edit)

        save_tpl_btn = QPushButton("Save Template")
        save_tpl_btn.clicked.connect(self._save_template)
        tpl_layout.addWidget(save_tpl_btn)

        tabs.addTab(template_tab, "Template")

        # Buttons
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self._on_ok)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _on_template_selected(self, name):
        content = self._template_manager.load_template(name)
        self._template_edit.setPlainText(content)

    def _save_template(self):
        name = self._template_combo.currentText()
        content = self._template_edit.toPlainText()
        self._template_manager.save_template(name, content)

    def _on_ok(self):
        self._save_template()
        self._settings["whisper_model"] = self._whisper_model.currentText()
        self._settings["language"] = self._language.currentText()
        self._settings["ollama_url"] = self._ollama_url.text()
        self._settings["ollama_model"] = self._ollama_model.text()
        self._settings["template"] = self._template_combo.currentText()
        self.settings_changed.emit(self._settings)
        self.accept()
