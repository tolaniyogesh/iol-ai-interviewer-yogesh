# AI Interview Assistant

An intelligent AI assistant that conducts technical interviews through a web-based interface with voice capabilities, real-time assessment, and comprehensive evaluation reports.

## 🎯 Features

### Core Capabilities
- **WebRTC-Based Web Interface**: Browser-based interviews with real-time voice interaction
- **Voice Capabilities**: Speech-to-Text (Azure STT) and Text-to-Speech (Azure TTS)
- **Real-Time Assessment**: Evaluate candidates during the interview across multiple dimensions
- **Dynamic Questioning**: Generate follow-up questions based on candidate responses
- **Structured Reporting**: Generate detailed evaluation reports in JSON, Markdown, or HTML
- **Configurable Templates**: Use predefined interview templates or create custom ones
- **Gemini LLM Integration**: Powered by Google's Gemini for intelligent conversation

### Assessment Framework
- Configurable scoring rubrics (1-5 scale)
- Evidence collection with quotes and context
- Weighted dimension scoring
- Overall recommendations (Strong Hire / Hire / No Hire / Strong No Hire)
- Automatic follow-up question suggestions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AI Interview Assistant                   │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Web UI     │    │   Speech     │    │     LLM      │
│  (WebRTC)    │    │  Processing  │    │  Provider    │
└──────────────┘    └──────────────┘    └──────────────┘
│                    │                    │
├─ Flask/SocketIO   ├─ Azure STT         └─ Gemini
├─ Real-time Audio  ├─ Azure TTS
└─ Browser-based    └─ Audio Processor
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ Interview Engine │
                    └──────────────────┘
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │Question  │  │Assessment│  │ Report   │
        │Generator │  │Framework │  │Generator │
        └──────────┘  └──────────┘  └──────────┘
```

## 📋 Requirements

- Python 3.9+
- Azure Speech Services account (for STT/TTS)
- Gemini API key (for LLM)
- Modern web browser with WebRTC support

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
git clone https://github.com/yourusername/ai-interview-assistant.git
cd ai-interview-assistant

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Gemini LLM
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL_NAME=gemini-2.0-flash-exp

# Azure Speech Services
AZURE_SPEECH_KEY=your_azure_speech_key_here
AZURE_SPEECH_REGION=eastus
AZURE_VOICE_NAME=en-US-JennyNeural

# Application Settings
ENABLE_REAL_TIME_ASSESSMENT=true
ENABLE_VOICE_MODE=true
ENABLE_TEXT_MODE=true
```

### 3. Get Required Credentials

#### Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy and paste into `.env`

#### Azure Speech Services
1. Create an [Azure account](https://azure.microsoft.com/)
2. Create a Speech Service resource
3. Copy the API key and region
4. Add to `.env`

See [Azure Speech Setup Guide](docs/AZURE_SPEECH_SETUP.md) for detailed instructions.

### 4. Run the Application

```bash
python web_app_fixed.py
```

The application will start on `http://localhost:5000`

### 5. Conduct an Interview

1. Open `http://localhost:5000` in your browser
2. Enter candidate name and select position
3. Choose an interview template
4. Click "Start Interview"
5. Allow microphone access when prompted
6. The AI will speak questions - respond via voice or text
7. Interview report is generated automatically at the end

## 📖 Usage

### Web Interface

The web interface provides:
- **Voice Mode**: Speak your answers (requires microphone)
- **Text Mode**: Type your answers
- **Hybrid Mode**: Switch between voice and text as needed
- **Real-time Transcription**: See your responses transcribed live
- **Progress Tracking**: Visual indicator of interview progress
- **Report Generation**: Automatic report creation at completion

### Interview Templates

Pre-built templates available in `templates/interviews/`:
- `backend-engineer.yaml` - Backend/Full-stack engineering roles
- `data-scientist.yaml` - Data science and ML roles
- `frontend-engineer.yaml` - Frontend development roles

## 🎨 Creating Custom Templates

Create a new YAML file in `templates/interviews/`:

```yaml
name: "Your Interview Name"
position: "Position Title"
description: "Interview description"
duration_minutes: 60

opening_statement: |
  Welcome! Thank you for joining us today...

closing_statement: |
  Thank you for your time and thoughtful responses...

sections:
  - name: "Technical Knowledge"
    duration_minutes: 20
    questions:
      - text: "Can you explain [concept]?"
        dimension: "technical_knowledge"
        duration_minutes: 5

rubric_dimensions:
  - name: "technical_knowledge"
    description: "Understanding of core concepts"
    weight: 1.5
    scoring_guide:
      1: "Minimal understanding"
      2: "Basic understanding"
      3: "Good understanding"
      4: "Strong understanding"
      5: "Expert level understanding"
```

## 📊 Report Output

Reports are generated in the `reports/` directory:

### JSON Report
```json
{
  "candidate_name": "John Doe",
  "position": "Backend Engineer",
  "interview_date": "2024-01-09T10:30:00",
  "overall_assessment": {
    "weighted_score": 4.2,
    "recommendation": "Hire",
    "dimension_scores": [...],
    "strengths": [...],
    "concerns": [...],
    "notable_quotes": [...]
  }
}
```

### HTML Report
Beautiful, formatted HTML report with:
- Candidate summary
- Overall recommendation with color coding
- Dimension scores with star ratings
- Key strengths and concerns
- Notable quotes
- Full transcript

## 📁 Project Structure

```
ai-interview-assistant/
├── src/
│   ├── assessment/          # Assessment framework and rubrics
│   ├── config/              # Configuration management
│   ├── interview/           # Interview engine and question generation
│   ├── llm/                 # LLM provider integrations
│   ├── reports/             # Report generation
│   ├── speech/              # Speech-to-text and text-to-speech
│   └── utils/               # Utilities and helpers
├── templates/
│   └── interviews/          # Interview templates (YAML)
├── static/                  # Web UI assets (CSS, JS)
├── templates/               # Web UI HTML templates
├── reports/                 # Generated reports
├── recordings/              # Audio recordings
├── transcripts/             # Interview transcripts
├── tests/                   # Unit and integration tests
├── docs/                    # Documentation
├── web_app_fixed.py         # Main web application
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md               # This file
```

## 🧪 Testing

Run tests:

```bash
# All tests
pytest

# With coverage
pytest --cov=src tests/

# Specific test file
pytest tests/unit/test_assessment.py
```

## 🔒 Security & Privacy

### Data Privacy
- All API keys stored in `.env` (never committed to git)
- Interview data encrypted at rest
- Recordings stored locally by default
- GDPR compliant data handling
- No data sent to third parties except Azure/Google APIs

### Best Practices
- ✅ Use strong, randomly generated API keys
- ✅ Enable MFA on all cloud accounts
- ✅ Rotate API keys every 90 days
- ✅ Use separate credentials per environment
- ❌ Never commit `.env` files
- ❌ Never share secrets via email or chat

## 🚢 Deployment

### Docker Deployment

```bash
# Build image
docker build -t ai-interview-assistant .

# Run container
docker run -p 5000:5000 --env-file .env ai-interview-assistant
```

### Cloud Deployment

The application can be deployed to:
- **Azure**: App Service or Container Instances
- **AWS**: ECS or Elastic Beanstalk
- **GCP**: Cloud Run or App Engine
- **Heroku**: Direct deployment

See [Deployment Guide](docs/DEPLOYMENT.md) for detailed instructions.

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please see CONTRIBUTING.md for guidelines.

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Check the documentation in `docs/`
- Review example templates in `templates/`

## 🙏 Acknowledgments

- Google Gemini for LLM capabilities
- Azure Cognitive Services for Speech processing
- Open source community

---

**Built with ❤️ for better technical interviews**
