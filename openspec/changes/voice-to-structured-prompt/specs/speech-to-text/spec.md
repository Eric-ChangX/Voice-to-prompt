## ADDED Requirements

### Requirement: Local Whisper transcription
The system SHALL use the openai-whisper library to transcribe audio to text locally. All inference SHALL run on CPU. The system SHALL support both tiny and base model sizes.

#### Scenario: Transcribe audio successfully
- **WHEN** an audio file is submitted for transcription
- **THEN** the system transcribes the audio using the selected Whisper model and returns the recognized text

#### Scenario: Transcription with progress indication
- **WHEN** transcription is in progress
- **THEN** the system SHALL display a progress indicator in the GUI to inform the user that processing is ongoing

### Requirement: Model selection
The system SHALL allow the user to choose between Whisper tiny and base models via a settings control.

#### Scenario: Switch Whisper model
- **WHEN** user selects a different Whisper model size in settings
- **THEN** the system loads the selected model for subsequent transcriptions

#### Scenario: First-time model download
- **WHEN** the selected Whisper model is not cached locally
- **THEN** the system SHALL download the model and display download progress to the user

### Requirement: Language handling
The system SHALL default to Chinese (zh) language for transcription. The user SHALL be able to change the language setting or set it to auto-detect.

#### Scenario: Chinese transcription
- **WHEN** audio containing Chinese speech is transcribed with language set to "zh"
- **THEN** the system returns accurate Chinese text output

#### Scenario: Auto-detect language
- **WHEN** language setting is set to "auto"
- **THEN** the system automatically detects the spoken language and transcribes accordingly
