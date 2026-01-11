# Using Azure Speech Services Instead of Google Cloud

This guide shows how to use Azure Speech Services instead of Google Cloud for speech processing.

## Why Use Azure?

- Already using Azure infrastructure
- Prefer Azure billing/management
- Better pricing for your use case
- Integration with other Azure services

## Setup Steps

### 1. Create Azure Speech Resource

1. Go to [Azure Portal](https://portal.azure.com)
2. Click **"Create a resource"**
3. Search for **"Speech"**
4. Click **"Speech"** by Microsoft
5. Click **"Create"**

**Configuration:**
- **Subscription**: Choose your subscription
- **Resource group**: Create new or use existing
- **Region**: Choose closest region (e.g., East US, West Europe)
- **Name**: `ai-interviewer-speech`
- **Pricing tier**: 
  - **Free (F0)**: 5 hours/month free
  - **Standard (S0)**: Pay as you go

6. Click **"Review + create"**
7. Click **"Create"**

### 2. Get Your Credentials

After resource is created:

1. Go to your Speech resource
2. Click **"Keys and Endpoint"** in left menu
3. Copy:
   - **KEY 1** (or KEY 2)
   - **REGION** (e.g., `eastus`, `westeurope`)

### 3. Update Environment Variables

Edit your `.env` file:

```env
# Azure Speech Services (instead of Google Cloud)
AZURE_SPEECH_KEY=your_key_here
AZURE_SPEECH_REGION=eastus

# Keep these for LLM
GEMINI_API_KEY=your_gemini_key
```

### 4. Install Azure Speech SDK

Add to `requirements.txt`:

```txt
azure-cognitiveservices-speech==1.34.0
```

Install:

```bash
pip install azure-cognitiveservices-speech==1.34.0
```

### 5. Update Configuration

Modify `src/config/settings.py`:

```python
class SpeechConfig(BaseModel):
    # Azure Speech (instead of Google)
    azure_speech_key: Optional[str] = None
    azure_speech_region: Optional[str] = None
    
    # OR keep Google Cloud
    google_credentials_path: Optional[str] = None
    
    # Common settings
    language_code: str = "en-US"
    sample_rate: int = 16000
    enable_voice_mode: bool = True
    enable_text_mode: bool = True
    use_azure_speech: bool = False  # Toggle between Azure/Google
```

Update `Settings.from_env()`:

```python
speech=SpeechConfig(
    azure_speech_key=os.getenv("AZURE_SPEECH_KEY"),
    azure_speech_region=os.getenv("AZURE_SPEECH_REGION"),
    google_credentials_path=os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    use_azure_speech=os.getenv("USE_AZURE_SPEECH", "false").lower() == "true",
),
```

### 6. Update Interview Engine

Modify `main.py` to choose speech provider:

```python
# Initialize speech services
if settings.speech.use_azure_speech:
    from src.speech.azure_speech_to_text import AzureSpeechToText
    from src.speech.azure_text_to_speech import AzureTextToSpeech
    
    speech_to_text = AzureSpeechToText(
        subscription_key=settings.speech.azure_speech_key,
        region=settings.speech.azure_speech_region,
        language=settings.speech.language_code
    )
    text_to_speech = AzureTextToSpeech(
        subscription_key=settings.speech.azure_speech_key,
        region=settings.speech.azure_speech_region,
        language=settings.speech.language_code
    )
else:
    # Use Google Cloud (existing code)
    from src.speech import SpeechToText, TextToSpeech
    
    speech_to_text = SpeechToText(
        credentials_path=settings.speech.google_credentials_path,
        language_code=settings.speech.language_code
    )
    text_to_speech = TextToSpeech(
        credentials_path=settings.speech.google_credentials_path,
        language_code=settings.speech.language_code
    )
```

## Usage with Azure

### Command Line

```bash
# Set environment variable to use Azure
set USE_AZURE_SPEECH=true

# Run interview
python web_app_fixed.py
# Then open http://localhost:5000 in your browser
```

### In .env File

```env
USE_AZURE_SPEECH=true
AZURE_SPEECH_KEY=your_azure_key
AZURE_SPEECH_REGION=eastus
```

## Pricing Comparison

### Google Cloud Speech
- **Free tier**: 60 minutes/month
- **Paid**: $0.006/15 seconds (~$1.44/hour)

### Azure Speech
- **Free tier**: 5 hours/month
- **Standard**: $1/hour for STT, $4-16/1M characters for TTS

**For this use case:** Azure is more cost-effective if you do >1 hour/month

## Feature Comparison

| Feature | Google Cloud | Azure |
|---------|-------------|-------|
| Speech-to-Text | ✅ | ✅ |
| Text-to-Speech | ✅ | ✅ |
| Real-time streaming | ✅ | ✅ |
| Neural voices | ✅ | ✅ |
| Custom models | ✅ | ✅ |
| Free tier | 60 min/month | 5 hours/month |
| Languages | 125+ | 100+ |

## Available Azure Voices

### English (US)
- `en-US-JennyNeural` (Female, default)
- `en-US-GuyNeural` (Male)
- `en-US-AriaNeural` (Female)
- `en-US-DavisNeural` (Male)

### English (UK)
- `en-GB-SoniaNeural` (Female)
- `en-GB-RyanNeural` (Male)

### Other Languages
- `es-ES-ElviraNeural` (Spanish)
- `fr-FR-DeniseNeural` (French)
- `de-DE-KatjaNeural` (German)
- [Full list](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support)

## Testing Azure Speech

```python
# test_azure_speech.py
import asyncio
from src.speech.azure_speech_to_text import AzureSpeechToText
from src.speech.azure_text_to_speech import AzureTextToSpeech

async def test():
    # Initialize
    stt = AzureSpeechToText(
        subscription_key="YOUR_KEY",
        region="eastus"
    )
    tts = AzureTextToSpeech(
        subscription_key="YOUR_KEY",
        region="eastus"
    )
    
    # Test TTS
    audio = await tts.synthesize_speech(
        "Hello, this is a test of Azure Speech Services.",
        output_file="test_output.wav"
    )
    print(f"✓ Generated {len(audio)} bytes of audio")
    
    # Test STT
    transcript = await stt.transcribe_audio_file("test_output.wav")
    print(f"✓ Transcribed: {transcript}")

asyncio.run(test())
```

## Troubleshooting

### Error: "Invalid subscription key"
- Verify key in Azure Portal
- Check region matches (e.g., `eastus` not `East US`)

### Error: "Region not supported"
- Use lowercase region code: `eastus`, `westeurope`
- Check [available regions](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/regions)

### Error: "Quota exceeded"
- Check usage in Azure Portal
- Upgrade from Free to Standard tier

## Recommendation

**Use Azure if:**
- ✅ Already using Azure for other services
- ✅ Need >1 hour/month (better free tier)
- ✅ Prefer Azure billing/management
- ✅ Using Azure OpenAI (keep everything in Azure)

**Use Google Cloud if:**
- ✅ Already using Google Cloud
- ✅ Using Gemini (Google's LLM)
- ✅ Need <1 hour/month
- ✅ Prefer Google's voice quality

**Both work equally well for this application!**
