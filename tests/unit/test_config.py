import pytest
from pathlib import Path
from src.config import Settings, TemplateLoader

def test_settings_creation():
    settings = Settings()
    
    assert settings.llm.provider == "gemini"
    assert settings.llm.temperature == 0.7
    assert settings.speech.language_code == "en-US"
    assert settings.interview.default_duration == 3600

def test_settings_ensure_directories(tmp_path):
    settings = Settings()
    settings.storage.reports_dir = tmp_path / "reports"
    settings.storage.recordings_dir = tmp_path / "recordings"
    settings.storage.transcripts_dir = tmp_path / "transcripts"
    
    settings.ensure_directories()
    
    assert settings.storage.reports_dir.exists()
    assert settings.storage.recordings_dir.exists()
    assert settings.storage.transcripts_dir.exists()

def test_template_loader_list_templates(tmp_path):
    templates_dir = tmp_path / "templates"
    interviews_dir = templates_dir / "interviews"
    interviews_dir.mkdir(parents=True)
    
    (interviews_dir / "test1.yaml").touch()
    (interviews_dir / "test2.yaml").touch()
    
    loader = TemplateLoader(templates_dir)
    templates = loader.list_templates()
    
    assert len(templates) == 2
    assert "test1" in templates
    assert "test2" in templates
