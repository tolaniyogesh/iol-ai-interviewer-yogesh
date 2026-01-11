# Setup Guide

Complete guide to setting up the AI Interview Assistant for production use.

## Prerequisites

- Python 3.9 or higher
- pip package manager
- Git
- Azure account for Speech Services
- Google account for Gemini API
- Modern web browser Chrome Edge or Firefox

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/tolaniyogesh/iol-ai-interviewer-yogesh.git
cd iol-ai-interviewer-yogesh
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Azure Speech Services Credentials

1. Go to Azure Portal at https://portal.azure.com
2. Create a new account or sign in
3. Click Create a resource
4. Search for Speech and select Speech by Microsoft
5. Click Create
6. Configure the following:
   - Subscription: Your subscription
   - Resource group: Create new or use existing
   - Region: Choose closest region like eastus or westeurope
   - Name: ai-interviewer-speech
   - Pricing tier: Free F0 or Standard S0
7. Click Review and create then Create
8. After creation go to resource
9. Click Keys and Endpoint in left menu
10. Copy KEY 1 and REGION

See AZURE_SPEECH_SETUP.md for detailed instructions.

### 5. Get Gemini API Key

1. Go to Google AI Studio at https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click Create API Key
4. Copy the generated API key

### 6. Configure Environment Variables

Create .env file:

```bash
cp .env.example .env
```

Edit .env with your credentials:

```env
# Gemini LLM Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL_NAME=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# Azure Speech Services
AZURE_SPEECH_KEY=your_azure_speech_key_here
AZURE_SPEECH_REGION=eastus
SPEECH_LANGUAGE=en-US
AZURE_VOICE_NAME=en-US-JennyNeural

# Application Settings
DEFAULT_INTERVIEW_DURATION=600
ENABLE_REAL_TIME_ASSESSMENT=true
ENABLE_VOICE_MODE=true
ENABLE_TEXT_MODE=true

# Storage Directories
REPORTS_DIR=./reports
RECORDINGS_DIR=./recordings
TRANSCRIPTS_DIR=./transcripts

# Logging
LOG_LEVEL=INFO
```

### 7. Create Required Directories

```bash
mkdir reports recordings transcripts
```

### 8. Verify Installation

Test that all dependencies are installed:

```bash
python -c "import azure.cognitiveservices.speech; import google.genai; import flask; print('All dependencies installed successfully')"
```

## Running the Application

### Start the Web Server

```bash
python web_app_fixed.py
```

Expected output:
```
 * Running on http://127.0.0.1:5000
 * Restarting with stat
```

### Access the Web Interface

1. Open your web browser
2. Navigate to http://localhost:5000
3. Allow microphone access when prompted
4. Start conducting interviews

## Testing Your Setup

### 1. Start the Server

```bash
python web_app_fixed.py
```

### 2. Open Browser

Navigate to http://localhost:5000

### 3. Check Logs

Look for these messages in the console:
```
 * Running on http://127.0.0.1:5000
 * Restarting with stat
```

### 4. Test Interview

Start a test interview and verify:
- Voice input works microphone captures audio
- AI responds with questions text-to-speech plays
- Text input works as fallback
- Report generates at end

## Troubleshooting

### Common Issues

**Issue: Module not found errors**

Solution:
```bash
pip install -r requirements.txt --force-reinstall
```

**Issue: Azure Speech authentication fails**

Solution:
- Verify AZURE_SPEECH_KEY is correct
- Check AZURE_SPEECH_REGION matches your resource lowercase like eastus
- Ensure Speech Service is enabled in Azure Portal

**Issue: Gemini API errors**

Solution:
- Verify GEMINI_API_KEY is correct
- Check API quota at Google AI Studio
- Try a different model name if needed
- Wait 24 hours if quota exceeded

**Issue: Microphone not working**

Solution:
- Allow microphone access in browser settings
- Check browser permissions Chrome Settings Privacy Microphone
- Try a different browser Chrome recommended
- Use text mode as fallback

**Issue: Port 5000 already in use**

Solution:
Edit web_app_fixed.py and change the port:
```python
if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)
```

**Issue: Reports not generating**

Solution:
- Check reports directory exists and has write permissions
- Verify Gemini API quota is available
- Review console logs for errors
- Ensure interview completes fully

## Production Deployment

### Environment Setup

1. Use production-grade server: Gunicorn or uWSGI instead of Flask dev server
2. Enable HTTPS: Use SSL certificates for secure communication
3. Set environment variables: Use secure secret management
4. Configure logging: Set LOG_LEVEL=WARNING or ERROR
5. Disable debug mode: Set debug=False in production

### Example Production Configuration

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 web_app_fixed:app
```

### Security Checklist

- All API keys stored securely not in code
- HTTPS enabled for production
- Debug mode disabled
- Proper error handling implemented
- Rate limiting configured
- CORS properly configured
- Input validation enabled
- Logs sanitized no sensitive data

## Next Steps

1. Review ARCHITECTURE.md for system architecture
2. Explore interview templates in templates/interviews/
3. Create custom interview templates
4. Review AZURE_SPEECH_SETUP.md for advanced configuration
5. Test with sample interviews
6. Deploy to production

## Support

If you encounter issues:
- Check the troubleshooting section above
- Review logs in the console
- Check documentation in docs/
- Verify all API keys are correct
- Ensure all dependencies are installed

## Quick Reference

**Start Application:**
```bash
python web_app_fixed.py
```

**Access Interface:**
```
http://localhost:5000
```

**Check Logs:**
View console output where you started the server

**Generate Reports:**
Reports automatically saved to reports/ directory

**Stop Application:**
Press Ctrl+C in the terminal
