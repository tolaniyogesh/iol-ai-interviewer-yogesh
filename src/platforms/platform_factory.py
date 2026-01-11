from typing import Dict, Any
from .base import BasePlatformIntegration
from .webrtc_integration import WebRTCIntegration

class PlatformFactory:
    """Factory for creating WebRTC platform integration"""
    
    @staticmethod
    def create_platform(platform_name: str, config: Dict[str, Any]) -> BasePlatformIntegration:
        """
        Create a WebRTC platform integration instance
        
        Args:
            platform_name: Must be "webrtc"
            config: Configuration dictionary
            
        Returns:
            WebRTCIntegration instance
            
        Raises:
            ValueError: If platform is not "webrtc"
        """
        platform = platform_name.lower()
        
        if platform == "webrtc":
            return WebRTCIntegration(config)
        else:
            raise ValueError(f"Only 'webrtc' platform is supported. Got: {platform_name}")
