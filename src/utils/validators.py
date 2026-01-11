import re
from typing import Dict, Any, List
from urllib.parse import urlparse

def validate_meeting_url(url: str, platform: str) -> bool:
    """Validate WebRTC meeting URL"""
    try:
        parsed = urlparse(url)
        
        if not parsed.scheme or not parsed.netloc:
            return False
        
        platform = platform.lower()
        
        if platform == "webrtc":
            return True
        
        return False
    
    except Exception:
        return False

def validate_api_keys(config: Dict[str, Any]) -> List[str]:
    """Validate required API keys for Gemini and Azure Speech"""
    missing_keys = []
    
    # Check Gemini API key
    if not config.get("llm", {}).get("gemini_api_key"):
        missing_keys.append("GEMINI_API_KEY")
    
    # Check Azure Speech credentials
    if not config.get("speech", {}).get("azure_speech_key"):
        missing_keys.append("AZURE_SPEECH_KEY")
    if not config.get("speech", {}).get("azure_speech_region"):
        missing_keys.append("AZURE_SPEECH_REGION")
    
    return missing_keys

def validate_template(template_data: Dict[str, Any]) -> List[str]:
    errors = []
    
    required_fields = ["name", "position", "sections"]
    for field in required_fields:
        if field not in template_data:
            errors.append(f"Missing required field: {field}")
    
    sections = template_data.get("sections", [])
    if not sections:
        errors.append("Template must have at least one section")
    
    for i, section in enumerate(sections):
        if "name" not in section:
            errors.append(f"Section {i} missing 'name' field")
        if "questions" not in section:
            errors.append(f"Section {i} missing 'questions' field")
    
    return errors
