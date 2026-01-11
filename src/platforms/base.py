from abc import ABC, abstractmethod
from typing import Optional, AsyncIterator, Dict, Any
from datetime import datetime

class CallSession:
    def __init__(self, session_id: str, platform: str, meeting_url: Optional[str] = None):
        self.session_id = session_id
        self.platform = platform
        self.meeting_url = meeting_url
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.participants = []
        self.is_active = False

    def add_participant(self, participant_id: str, participant_name: str):
        self.participants.append({
            "id": participant_id,
            "name": participant_name,
            "joined_at": datetime.now()
        })

    def end_session(self):
        self.end_time = datetime.now()
        self.is_active = False

class BasePlatformIntegration(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_session: Optional[CallSession] = None

    @abstractmethod
    async def join_call(self, meeting_url: str, **kwargs) -> CallSession:
        pass

    @abstractmethod
    async def leave_call(self):
        pass

    @abstractmethod
    async def send_message(self, message: str):
        pass

    @abstractmethod
    async def get_audio_stream(self) -> AsyncIterator[bytes]:
        pass

    @abstractmethod
    async def send_audio(self, audio_data: bytes):
        pass

    @abstractmethod
    async def start_recording(self, output_path: str):
        pass

    @abstractmethod
    async def stop_recording(self) -> str:
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        pass

    def get_session_info(self) -> Optional[Dict[str, Any]]:
        if not self.current_session:
            return None
        
        return {
            "session_id": self.current_session.session_id,
            "platform": self.current_session.platform,
            "meeting_url": self.current_session.meeting_url,
            "start_time": self.current_session.start_time.isoformat(),
            "is_active": self.current_session.is_active,
            "participants": self.current_session.participants,
        }
