## 1. Project Setup

- [x] 1.1 Create project directory structure (src/, src/ui/, src/core/, src/config/, src/config/templates/)
- [x] 1.2 Create requirements.txt with dependencies (PySide6, openai-whisper, sounddevice, soundfile, requests)
- [x] 1.3 Create main.py entry point with QApplication bootstrap

## 2. Audio Input

- [x] 2.1 Implement AudioRecorder class with start/stop recording using sounddevice (16kHz, mono, 16-bit PCM WAV output)
- [x] 2.2 Add audio device enumeration and selection support
- [x] 2.3 Implement audio file import supporting WAV, MP3, M4A, FLAC formats
- [x] 2.4 Add drag-and-drop file import support in the GUI

## 3. Speech-to-Text

- [x] 3.1 Implement Transcriber class wrapping openai-whisper with model loading (tiny/base)
- [x] 3.2 Add transcription execution in background thread with progress signal
- [x] 3.3 Add language configuration support (default: zh, option: auto-detect)
- [x] 3.4 Handle first-time model download with progress indication

## 4. Text Structuring

- [x] 4.1 Implement Structurer class calling Ollama REST API (POST /api/generate) with streaming response
- [x] 4.2 Add Ollama service connectivity check (service running + model available)
- [x] 4.3 Implement TemplateManager for loading/saving/listing structuring templates
- [x] 4.4 Create default structuring template that instructs LLM to produce numbered, sectioned output

## 5. Desktop GUI

- [x] 5.1 Build MainWindow layout with PySide6: control area (top), raw transcription area (middle), structured output area (bottom)
- [x] 5.2 Implement recording controls (Start/Stop button with timer, Import Audio button)
- [x] 5.3 Implement editable output text area with Copy to Clipboard button
- [x] 5.4 Add status bar showing current processing stage (Recording/Transcribing/Structuring)
- [x] 5.5 Add settings panel/dialog for Whisper model, language, Ollama model, and template selection
- [x] 5.6 Wire up full pipeline: record/import → transcribe → structure → display

## 6. Integration and Polish

- [x] 6.1 Add startup check for Ollama service with user-friendly error messages and guidance
- [x] 6.2 Add error handling for all failure scenarios (no mic, Ollama down, model missing, unsupported file)
- [x] 6.3 Test end-to-end pipeline: microphone recording → transcription → structuring → copy
- [x] 6.4 Test end-to-end pipeline: file import → transcription → structuring → copy
