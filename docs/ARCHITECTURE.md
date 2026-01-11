# Architecture Documentation

## System Overview

The AI Interview Assistant is built with a modular architecture that separates concerns into distinct layers:

1. **Web Interface Layer** - WebRTC-based browser interface
2. **Speech Processing Layer** - Manages STT/TTS operations
3. **LLM Integration Layer** - Interfaces with Gemini
4. **Interview Engine** - Orchestrates the interview flow
5. **Assessment Framework** - Evaluates candidate responses
6. **Report Generation** - Creates structured output reports

## Component Details

### Web Interface (`web_app_fixed.py`)

**Purpose**: Provide browser-based interview interface with WebRTC

**Components**:
- Flask web server
- SocketIO for real-time communication
- WebRTC for audio streaming
- Browser-based UI

**Key Features**:
- Real-time voice interaction
- Text input fallback
- Progress tracking
- Session management
- Audio recording

### Speech Processing (`src/speech/`)

**Purpose**: Handle audio input/output and transcription

**Components**:
- `AzureSpeechToText`: Azure Cognitive Services STT integration
  - Real-time streaming transcription
  - Batch file transcription
  - Automatic punctuation and word timing
- `AzureTextToSpeech`: Azure Cognitive Services TTS
  - Natural voice synthesis
  - Configurable voice parameters
  - Multiple language support
- `AudioProcessor`: Audio manipulation utilities
  - Format conversion
  - Normalization
  - Silence detection

### LLM Integration (`src/llm/`)

**Purpose**: Provide interface to Gemini LLM

**Components**:
- `BaseLLMProvider`: Abstract provider interface
- `GeminiProvider`: Google Gemini integration
- `LLMFactory`: Factory for provider instantiation

**Features**:
- Streaming response support
- Conversation context management
- Configurable parameters (temperature, max_tokens)
- Consistent error handling

### Interview Engine (`src/interview/`)

**Purpose**: Orchestrate the interview process

**Components**:
- `InterviewEngine`: Main orchestrator
  - Manages interview lifecycle
  - Coordinates all components
  - Handles timing and pacing
  - Real-time assessment integration
- `QuestionGenerator`: Dynamic question generation
  - Follow-up question creation
  - Adaptive difficulty adjustment
  - Context-aware questioning
- `ConversationManager`: Conversation state management
  - Turn-by-turn tracking
  - Section organization
  - Transcript generation

**Flow**:
1. Start web session
2. Present opening statement
3. Iterate through interview sections
4. Ask questions and collect responses
5. Perform real-time assessments
6. Generate follow-up questions as needed
7. Present closing statement
8. Generate final assessment and report

### Assessment Framework (`src/assessment/`)

**Purpose**: Evaluate candidate responses and generate scores

**Components**:
- `Assessor`: Main assessment engine
  - Response evaluation using LLM
  - Dimension scoring
  - Overall assessment generation
- `Rubric`: Scoring framework
  - Dimension definitions
  - Weighted scoring
  - Recommendation mapping
- `EvidenceCollector`: Evidence tracking
  - Quote collection
  - Context preservation

**Scoring Process**:
1. Parse candidate response
2. Compare against rubric criteria
3. Generate score (1-5) with justification
4. Collect supporting evidence
5. Calculate weighted overall score
6. Generate recommendation

### Report Generation (`src/reports/`)

**Purpose**: Create structured output reports

**Components**:
- `ReportGenerator`: Report creation orchestrator
- `ReportFormatter`: Multi-format output
  - JSON: Machine-readable structured data
  - Markdown: Human-readable text format
  - HTML: Rich formatted web view

**Report Structure**:
- Candidate summary
- Overall recommendation
- Dimension scores with justifications
- Key strengths and concerns
- Notable quotes
- Follow-up questions
- Full transcript

## Data Flow

```
User Input (Voice/Text in Browser)
        ↓
WebRTC/SocketIO
        ↓
Speech-to-Text (if voice)
        ↓
Interview Engine
        ↓
Gemini LLM (Question Generation)
        ↓
Text-to-Speech (if voice)
        ↓
Browser Output (Audio/Text)
        ↓
Assessment Framework (Real-time)
        ↓
Evidence Collection
        ↓
Report Generation
```

## Configuration Management

**Settings Hierarchy**:
1. Environment variables (.env)
2. Configuration objects (Settings)
3. Template files (YAML)
4. Runtime arguments

**Template System**:
- YAML-based interview templates
- Configurable rubrics
- Section-based organization
- Question metadata (dimension, duration)

## Security Considerations

- API keys stored in environment variables
- No hardcoded secrets
- Encrypted data at rest
- Secure credential handling
- HTTPS for production deployment

## Scalability

**Current Design**:
- Single interview per instance
- Local file-based storage
- Synchronous interview flow

**Future Enhancements**:
- Multi-interview support
- Database integration
- Cloud storage integration
- Async interview handling

## Error Handling

**Strategy**:
- Graceful degradation
- Comprehensive logging
- Edge case handling (silence, technical issues)
- Retry mechanisms for API calls
- User-friendly error messages

## Testing Strategy

**Unit Tests**:
- Individual component testing
- Mock external dependencies
- Edge case coverage

**Integration Tests**:
- End-to-end workflow testing
- Web interface testing
- LLM provider testing

**Test Coverage**:
- Target: >80% code coverage
- Focus on critical paths
- Automated CI/CD testing
