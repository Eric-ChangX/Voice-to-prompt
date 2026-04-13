import sys
import os

# Ensure src/ is on the path for imports
sys.path.insert(0, os.path.dirname(__file__))

from PySide6.QtWidgets import QApplication, QMessageBox
from ui.main_window import MainWindow
from core.structurer import Structurer


def check_ollama():
    s = Structurer()
    service_ok, model_ok, models = s.check_service()
    if not service_ok:
        QMessageBox.warning(
            None,
            "Ollama Not Running",
            "Ollama service is not running.\n\n"
            "Please install and start Ollama:\n"
            "1. Download from https://ollama.com\n"
            "2. Run: ollama serve\n\n"
            "The app will still launch, but text structuring will not work.",
        )
    elif not model_ok:
        QMessageBox.warning(
            None,
            "Model Not Found",
            f"The configured model is not available in Ollama.\n\n"
            f"Available models: {', '.join(models) if models else 'none'}\n\n"
            f"Pull the model with:\n  ollama pull qwen3.5:9b\n\n"
            "The app will still launch, but text structuring will not work.",
        )


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Voice to Prompt")
    check_ollama()
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
