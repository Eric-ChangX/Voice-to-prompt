import whisper
from PySide6.QtCore import QObject, QThread, Signal


class TranscribeWorker(QThread):
    finished = Signal(str)  # transcribed text
    error = Signal(str)
    progress = Signal(str)  # status message

    def __init__(self, model, audio_path, language, parent=None):
        super().__init__(parent)
        self._model = model
        self._audio_path = audio_path
        self._language = language

    def run(self):
        try:
            self.progress.emit("Loading audio...")
            options = {}
            if self._language and self._language != "auto":
                options["language"] = self._language

            self.progress.emit("Transcribing...")
            result = self._model.transcribe(self._audio_path, **options)
            self.finished.emit(result["text"].strip())
        except Exception as e:
            self.error.emit(str(e))


class Transcriber(QObject):
    transcription_finished = Signal(str)
    transcription_error = Signal(str)
    transcription_progress = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._model = None
        self._model_name = "tiny"
        self._language = "zh"
        self._worker = None

    @property
    def model_name(self):
        return self._model_name

    @model_name.setter
    def model_name(self, name):
        if name != self._model_name:
            self._model_name = name
            self._model = None  # force reload

    @property
    def language(self):
        return self._language

    @language.setter
    def language(self, lang):
        self._language = lang

    def load_model(self):
        if self._model is None:
            self.transcription_progress.emit(
                f"Loading Whisper {self._model_name} model (first time may download)..."
            )
            self._model = whisper.load_model(self._model_name)
        return self._model

    def transcribe(self, audio_path):
        model = self.load_model()
        self._worker = TranscribeWorker(model, audio_path, self._language)
        self._worker.finished.connect(self.transcription_finished.emit)
        self._worker.error.connect(self.transcription_error.emit)
        self._worker.progress.connect(self.transcription_progress.emit)
        self._worker.start()
