import json
import requests
from PySide6.QtCore import QObject, QThread, Signal


class StructureWorker(QThread):
    token_received = Signal(str)  # streaming token
    finished = Signal(str)  # full response
    error = Signal(str)
    progress = Signal(str)

    def __init__(self, base_url, model, prompt, parent=None):
        super().__init__(parent)
        self._base_url = base_url
        self._model = model
        self._prompt = prompt

    def run(self):
        try:
            self.progress.emit("Sending to LLM...")
            url = f"{self._base_url}/api/generate"
            payload = {
                "model": self._model,
                "prompt": self._prompt,
                "stream": True,
            }

            response = requests.post(url, json=payload, stream=True, timeout=300)
            response.raise_for_status()

            full_text = []
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    token = data.get("response", "")
                    if token:
                        full_text.append(token)
                        self.token_received.emit(token)
                    if data.get("done", False):
                        break

            self.finished.emit("".join(full_text))
        except requests.ConnectionError:
            self.error.emit(
                "Cannot connect to Ollama service. Please ensure Ollama is running.\n"
                "Start it with: ollama serve"
            )
        except requests.HTTPError as e:
            self.error.emit(f"Ollama HTTP error: {e}")
        except Exception as e:
            self.error.emit(str(e))


class Structurer(QObject):
    structuring_token = Signal(str)
    structuring_finished = Signal(str)
    structuring_error = Signal(str)
    structuring_progress = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._base_url = "http://localhost:11434"
        self._model = "qwen3.5:9b"
        self._worker = None

    @property
    def base_url(self):
        return self._base_url

    @base_url.setter
    def base_url(self, url):
        self._base_url = url

    @property
    def model(self):
        return self._model

    @model.setter
    def model(self, model_name):
        self._model = model_name

    def check_service(self):
        try:
            resp = requests.get(f"{self._base_url}/api/tags", timeout=5)
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            # Check if model (with or without tag) is available
            model_base = self._model.split(":")[0]
            available = any(model_base in m for m in models)
            return True, available, models
        except requests.ConnectionError:
            return False, False, []
        except Exception:
            return False, False, []

    def structure(self, text, template):
        prompt = template.replace("{{TEXT}}", text)
        self._worker = StructureWorker(
            self._base_url, self._model, prompt
        )
        self._worker.token_received.connect(self.structuring_token.emit)
        self._worker.finished.connect(self.structuring_finished.emit)
        self._worker.error.connect(self.structuring_error.emit)
        self._worker.progress.connect(self.structuring_progress.emit)
        self._worker.start()
