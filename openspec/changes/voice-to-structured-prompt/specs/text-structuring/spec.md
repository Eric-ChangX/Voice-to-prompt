## ADDED Requirements

### Requirement: LLM-based text structuring
The system SHALL call the local Ollama service to structure transcribed text into a well-organized Prompt. The system SHALL send the raw transcription text along with a structuring template to the LLM and return the formatted result.

#### Scenario: Structure transcribed text
- **WHEN** transcription completes and raw text is available
- **THEN** the system sends the text to the Ollama LLM and displays the structured Prompt in the output area

#### Scenario: Structuring with progress indication
- **WHEN** LLM structuring is in progress
- **THEN** the system SHALL display a progress indicator and stream the LLM output token-by-token into the output area

### Requirement: Ollama service connectivity
The system SHALL verify that the Ollama service is running and the required model is available before attempting structuring.

#### Scenario: Ollama service not running
- **WHEN** the system attempts to call Ollama but the service is not running
- **THEN** the system SHALL display an error message with instructions to start the Ollama service

#### Scenario: Required model not available
- **WHEN** the system connects to Ollama but the configured model is not pulled
- **THEN** the system SHALL display an error message with the command to pull the model (e.g., `ollama pull qwen3.5:9b`)

### Requirement: Configurable structuring template
The system SHALL support configurable Prompt templates that control the LLM's structuring behavior. Templates SHALL be stored as text files and editable by the user.

#### Scenario: Use default template
- **WHEN** user has not configured a custom template
- **THEN** the system uses the built-in default template that instructs the LLM to organize text into numbered sections with clear headings

#### Scenario: Select custom template
- **WHEN** user selects a different template from the template dropdown
- **THEN** the system uses the selected template for subsequent structuring operations

#### Scenario: Edit template
- **WHEN** user opens the template editor and modifies a template
- **THEN** the changes are saved and applied to subsequent structuring operations

### Requirement: Configurable model selection
The system SHALL allow the user to configure which Ollama model to use for text structuring via settings.

#### Scenario: Change LLM model
- **WHEN** user changes the Ollama model name in settings
- **THEN** subsequent structuring requests use the newly configured model
