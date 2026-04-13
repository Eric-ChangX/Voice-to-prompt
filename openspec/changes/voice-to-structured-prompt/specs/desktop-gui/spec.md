## ADDED Requirements

### Requirement: Main window layout
The system SHALL provide a single-window desktop GUI built with PySide6. The window SHALL contain: an audio input control area (top), a raw transcription display area (middle), and a structured output area (bottom).

#### Scenario: Application launch
- **WHEN** user launches the application
- **THEN** the main window appears with all controls visible and the application title "Voice to Prompt"

#### Scenario: Window resizing
- **WHEN** user resizes the application window
- **THEN** the text areas SHALL resize proportionally to fill available space

### Requirement: Recording controls
The system SHALL provide a "Start Recording" button and an "Import Audio" button in the control area. During recording, a timer SHALL display the elapsed recording time.

#### Scenario: Idle state controls
- **WHEN** the application is idle (not recording or processing)
- **THEN** the "Start Recording" and "Import Audio" buttons are enabled

#### Scenario: Recording state controls
- **WHEN** a recording is in progress
- **THEN** the "Start Recording" button changes to "Stop Recording", the "Import Audio" button is disabled, and a recording timer is visible

### Requirement: Editable output area
The system SHALL display the structured Prompt in an editable text area. The user SHALL be able to manually modify the output text before copying.

#### Scenario: Edit structured output
- **WHEN** user clicks into the output text area and types
- **THEN** the text is modified in place and the modified version is used for subsequent copy operations

### Requirement: Copy to clipboard
The system SHALL provide a "Copy to Clipboard" button that copies the content of the structured output area to the system clipboard.

#### Scenario: Copy structured output
- **WHEN** user clicks "Copy to Clipboard"
- **THEN** the entire content of the output text area is copied to the system clipboard and a brief confirmation message is shown

#### Scenario: Copy when output is empty
- **WHEN** user clicks "Copy to Clipboard" but the output area is empty
- **THEN** the system SHALL display a message indicating there is no content to copy

### Requirement: Processing status feedback
The system SHALL provide visual feedback during all processing stages (recording, transcribing, structuring).

#### Scenario: Processing pipeline feedback
- **WHEN** any processing stage is active
- **THEN** the system displays a status bar or label indicating the current stage (e.g., "Recording...", "Transcribing...", "Structuring...")

### Requirement: Settings panel
The system SHALL provide a settings panel accessible from the main window for configuring Whisper model size, language, Ollama model name, and structuring template selection.

#### Scenario: Open settings
- **WHEN** user clicks the settings button
- **THEN** a settings panel or dialog appears with configurable options for Whisper model, language, Ollama model, and template selection
