from typing import List, Dict, Any, Optional
from loguru import logger
from ..llm.base import BaseLLMProvider, Message
from ..config.template_loader import InterviewTemplate

class QuestionGenerator:
    def __init__(self, llm_provider: BaseLLMProvider, template: InterviewTemplate):
        self.llm_provider = llm_provider
        self.template = template
        self.asked_questions: List[str] = []
        self.current_section_index = 0
    
    async def generate_follow_up_question(
        self,
        original_question: str,
        candidate_response: str,
        conversation_context: List[Dict[str, str]]
    ) -> str:
        try:
            context_text = self._format_conversation_context(conversation_context[-5:])
            
            prompt = f"""You are conducting a technical interview. Based on the candidate's response, generate a relevant follow-up question to probe deeper.

Original Question: {original_question}

Candidate's Response: {candidate_response}

Recent Conversation:
{context_text}

Generate a follow-up question that:
1. Probes deeper into their answer
2. Clarifies any ambiguities
3. Tests their understanding further
4. Is natural and conversational

Provide only the follow-up question, nothing else."""
            
            messages = [
                Message(role="system", content="You are an expert technical interviewer."),
                Message(role="user", content=prompt)
            ]
            
            follow_up = await self.llm_provider.generate(messages)
            follow_up = follow_up.strip()
            
            self.asked_questions.append(follow_up)
            logger.info(f"Generated follow-up question: {follow_up[:50]}...")
            
            return follow_up
        
        except Exception as e:
            logger.error(f"Error generating follow-up question: {e}")
            return "Could you elaborate more on that?"
    
    async def generate_adaptive_question(
        self,
        dimension: str,
        difficulty_level: str,
        conversation_context: List[Dict[str, str]]
    ) -> str:
        try:
            context_text = self._format_conversation_context(conversation_context[-5:])
            
            prompt = f"""Generate a {difficulty_level} difficulty interview question for assessing: {dimension}

Recent Conversation:
{context_text}

Requirements:
1. The question should be different from previously asked questions
2. Difficulty level: {difficulty_level}
3. Focus on: {dimension}
4. Be specific and technical
5. Avoid yes/no questions

Provide only the question, nothing else."""
            
            messages = [
                Message(role="system", content="You are an expert technical interviewer."),
                Message(role="user", content=prompt)
            ]
            
            question = await self.llm_provider.generate(messages)
            question = question.strip()
            
            self.asked_questions.append(question)
            logger.info(f"Generated adaptive question: {question[:50]}...")
            
            return question
        
        except Exception as e:
            logger.error(f"Error generating adaptive question: {e}")
            return f"Can you tell me about your experience with {dimension}?"
    
    def get_next_scripted_question(self) -> Optional[Dict[str, Any]]:
        if self.current_section_index >= len(self.template.sections):
            return None
        
        section = self.template.sections[self.current_section_index]
        
        questions = section.get("questions", [])
        if not questions:
            self.current_section_index += 1
            return self.get_next_scripted_question()
        
        question_data = questions[0]
        
        return {
            "section": section.get("name", "General"),
            "question": question_data.get("text", ""),
            "dimension": question_data.get("dimension", "general"),
            "expected_duration": question_data.get("duration_minutes", 5)
        }
    
    def advance_to_next_section(self):
        self.current_section_index += 1
        logger.info(f"Advanced to section {self.current_section_index}")
    
    def should_ask_follow_up(self, response_length: int, response_quality: str) -> bool:
        if response_length < 50:
            return True
        
        if response_quality in ["poor", "unclear"]:
            return True
        
        return False
    
    def _format_conversation_context(self, context: List[Dict[str, str]]) -> str:
        formatted = []
        for turn in context:
            role = turn.get("role", "unknown").upper()
            content = turn.get("content", "")
            formatted.append(f"{role}: {content}")
        return "\n\n".join(formatted)
    
    def get_asked_questions(self) -> List[str]:
        return self.asked_questions
    
    def reset(self):
        self.asked_questions.clear()
        self.current_section_index = 0
