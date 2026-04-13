## ADDED Requirements

### Requirement: Microphone recording
The system SHALL provide microphone recording capability with start and stop controls. Audio SHALL be captured at 16kHz sample rate, mono channel, 16-bit PCM format (WAV). The system SHALL use the system default audio input device by default.

#### Scenario: Start and stop recording
- **WHEN** user clicks the "Start Recording" button
- **THEN** the system begins capturing audio from the microphone, the button changes to "Stop Recording", and a recording duration timer is displayed

#### Scenario: Stop recording
- **WHEN** user clicks the "Stop Recording" button during an active recording
- **THEN** the system stops capturing audio, saves the recording as a temporary WAV file, and automatically sends it to the speech-to-text pipeline

#### Scenario: No microphone available
- **WHEN** user clicks "Start Recording" but no audio input device is detected
- **THEN** the system SHALL display an error message indicating no microphone is found

### Requirement: Audio file import
The system SHALL support importing audio files via file chooser dialog and drag-and-drop. Supported formats SHALL include WAV, MP3, M4A, and FLAC.

#### Scenario: Import via file chooser
- **WHEN** user clicks the "Import Audio" button and selects a supported audio file
- **THEN** the system loads the file and automatically sends it to the speech-to-text pipeline

#### Scenario: Import via drag and drop
- **WHEN** user drags a supported audio file into the application window
- **THEN** the system accepts the file and automatically sends it to the speech-to-text pipeline

#### Scenario: Unsupported file format
- **WHEN** user attempts to import a file with an unsupported format
- **THEN** the system SHALL display an error message listing the supported audio formats

### Requirement: Audio device selection
The system SHALL provide a dropdown to select the audio input device from available system devices.

#### Scenario: Select audio device
- **WHEN** user opens the audio device dropdown
- **THEN** the system lists all available audio input devices, with the system default device pre-selected
