import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

class LLMConfig(BaseModel):
    """Gemini LLM configuration"""
    gemini_api_key: Optional[str] = None
    model_name: str = "gemini-pro"
    temperature: float = 0.7
    max_tokens: int = 2000

class SpeechConfig(BaseModel):
    """Azure Speech Services configuration"""
    azure_speech_key: Optional[str] = None
    azure_speech_region: Optional[str] = None
    language_code: str = "en-US"
    voice_name: str = "en-US-JennyNeural"
    sample_rate: int = 16000
    enable_voice_mode: bool = True
    enable_text_mode: bool = True

class InterviewConfig(BaseModel):
    default_duration: int = 3600
    enable_real_time_assessment: bool = True
    response_latency_threshold: float = 2.0
    silence_timeout: int = 10

class StorageConfig(BaseModel):
    reports_dir: Path = Path("./reports")
    recordings_dir: Path = Path("./recordings")
    transcripts_dir: Path = Path("./transcripts")
    templates_dir: Path = Path("./templates")

class Settings(BaseModel):
    llm: LLMConfig = Field(default_factory=LLMConfig)
    speech: SpeechConfig = Field(default_factory=SpeechConfig)
    interview: InterviewConfig = Field(default_factory=InterviewConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from environment variables"""
        return cls(
            llm=LLMConfig(
                gemini_api_key=os.getenv("GEMINI_API_KEY"),
                model_name=os.getenv("GEMINI_MODEL_NAME", "gemini-pro"),
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("LLM_MAX_TOKENS", "2000")),
            ),
            speech=SpeechConfig(
                azure_speech_key=os.getenv("AZURE_SPEECH_KEY"),
                azure_speech_region=os.getenv("AZURE_SPEECH_REGION"),
                language_code=os.getenv("SPEECH_LANGUAGE", "en-US"),
                voice_name=os.getenv("AZURE_VOICE_NAME", "en-US-JennyNeural"),
                enable_voice_mode=os.getenv("ENABLE_VOICE_MODE", "true").lower() == "true",
                enable_text_mode=os.getenv("ENABLE_TEXT_MODE", "true").lower() == "true",
            ),
            interview=InterviewConfig(
                default_duration=int(os.getenv("DEFAULT_INTERVIEW_DURATION", "3600")),
                enable_real_time_assessment=os.getenv("ENABLE_REAL_TIME_ASSESSMENT", "true").lower() == "true",
            ),
            storage=StorageConfig(
                reports_dir=Path(os.getenv("REPORTS_DIR", "./reports")),
                recordings_dir=Path(os.getenv("RECORDINGS_DIR", "./recordings")),
                transcripts_dir=Path(os.getenv("TRANSCRIPTS_DIR", "./transcripts")),
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

    def ensure_directories(self):
        self.storage.reports_dir.mkdir(parents=True, exist_ok=True)
        self.storage.recordings_dir.mkdir(parents=True, exist_ok=True)
        self.storage.transcripts_dir.mkdir(parents=True, exist_ok=True)
