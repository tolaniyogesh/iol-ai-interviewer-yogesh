from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel

class ConversationTurn(BaseModel):
    role: str
    content: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

class ConversationManager:
    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.conversation_history: List[ConversationTurn] = []
        self.current_section: Optional[str] = None
        self.section_history: Dict[str, List[ConversationTurn]] = {}
    
    def add_turn(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        turn = ConversationTurn(
            role=role,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        self.conversation_history.append(turn)
        
        if self.current_section:
            if self.current_section not in self.section_history:
                self.section_history[self.current_section] = []
            self.section_history[self.current_section].append(turn)
        
        if len(self.conversation_history) > self.max_history:
            self.conversation_history.pop(0)
    
    def add_system_message(self, content: str):
        self.add_turn("system", content)
    
    def add_assistant_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        self.add_turn("assistant", content, metadata)
    
    def add_user_message(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        self.add_turn("user", content, metadata)
    
    def set_section(self, section_name: str):
        self.current_section = section_name
    
    def get_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        history = self.conversation_history
        if limit:
            history = history[-limit:]
        return [turn.dict() for turn in history]
    
    def get_section_history(self, section_name: str) -> List[Dict[str, Any]]:
        return [turn.dict() for turn in self.section_history.get(section_name, [])]
    
    def get_last_n_turns(self, n: int) -> List[ConversationTurn]:
        return self.conversation_history[-n:]
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        return {
            "total_turns": len(self.conversation_history),
            "sections": list(self.section_history.keys()),
            "turns_per_section": {
                section: len(turns) for section, turns in self.section_history.items()
            }
        }
    
    def clear(self):
        self.conversation_history.clear()
        self.section_history.clear()
        self.current_section = None
    
    def export_transcript(self) -> str:
        transcript = []
        for turn in self.conversation_history:
            timestamp_str = turn.timestamp.strftime("%H:%M:%S")
            transcript.append(f"[{timestamp_str}] {turn.role.upper()}: {turn.content}")
        return "\n\n".join(transcript)
