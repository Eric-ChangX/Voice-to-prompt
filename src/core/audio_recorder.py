import tempfile
import threading
import numpy as np
import sounddevice as sd
import soundfile as sf
from PySide6.QtCore import QObject, Signal


class AudioRecorder(QObject):
    recording_started = Signal()
    recording_stopped = Signal(str)  # path to saved WAV file
    error_occurred = Signal(str)
    level_changed = Signal(float)  # audio level for visual feedback

    SAMPLE_RATE = 16000
    CHANNELS = 1
    DTYPE = "int16"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_recording = False
        self._frames = []
        self._stream = None
        self._device = None
        self._lock = threading.Lock()

    @property
    def is_recording(self):
        return self._is_recording

    @property
    def device(self):
        return self._device

    @device.setter
    def device(self, device_index):
        self._device = device_index

    @staticmethod
    def list_devices():
        devices = sd.query_devices()
        input_devices = []
        for i, dev in enumerate(devices):
            if dev["max_input_channels"] > 0:
                input_devices.append((i, dev["name"]))
        return input_devices

    def start(self):
        if self._is_recording:
            return

        self._frames = []

        try:
            self._stream = sd.InputStream(
                samplerate=self.SAMPLE_RATE,
                channels=self.CHANNELS,
                dtype=self.DTYPE,
                device=self._device,
                callback=self._audio_callback,
            )
            self._stream.start()
            self._is_recording = True
            self.recording_started.emit()
        except Exception as e:
            self.error_occurred.emit(str(e))

    def stop(self):
        if not self._is_recording:
            return

        self._is_recording = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        with self._lock:
            if not self._frames:
                self.error_occurred.emit("No audio data recorded.")
                return
            audio_data = np.concatenate(self._frames, axis=0)

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.close()
        sf.write(tmp.name, audio_data, self.SAMPLE_RATE, subtype="PCM_16")
        self.recording_stopped.emit(tmp.name)

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            pass  # ignore minor xruns
        with self._lock:
            self._frames.append(indata.copy())
        level = float(np.abs(indata).mean())
        self.level_changed.emit(level)
