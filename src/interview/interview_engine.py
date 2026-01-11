import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from loguru import logger
from ..llm.base import BaseLLMProvider, Message
from ..speech import AzureSpeechToText, AzureTextToSpeech
from ..platforms.base import BasePlatformIntegration
from ..assessment import Assessor, Rubric
from ..config.template_loader import InterviewTemplate
from .conversation_manager import ConversationManager
from .question_generator import QuestionGenerator

class InterviewEngine:
    def __init__(
        self,
        llm_provider: BaseLLMProvider,
        platform: BasePlatformIntegration,
        template: InterviewTemplate,
        rubric: Rubric,
        speech_to_text: Optional[AzureSpeechToText] = None,
        text_to_speech: Optional[AzureTextToSpeech] = None,
        enable_voice: bool = True,
        enable_text: bool = True,
    ):
        self.llm_provider = llm_provider
        self.platform = platform
        self.template = template
        self.rubric = rubric
        self.speech_to_text = speech_to_text
        self.text_to_speech = text_to_speech
        self.enable_voice = enable_voice and speech_to_text is not None
        self.enable_text = enable_text
        
        self.conversation_manager = ConversationManager()
        self.question_generator = QuestionGenerator(llm_provider, template)
        self.assessor = Assessor(llm_provider, rubric)
        
        self.interview_start_time: Optional[datetime] = None
        self.interview_end_time: Optional[datetime] = None
        self.is_running = False
        self.silence_timeout = 10
        self.candidate_name: Optional[str] = None
    
    async def start_interview(self, candidate_name: str, meeting_url: str):
        try:
            logger.info(f"Starting interview for {candidate_name}")
            self.candidate_name = candidate_name
            self.interview_start_time = datetime.now()
            self.is_running = True
            
            await self.platform.join_call(meeting_url)
            
            opening = self.template.opening_statement or f"Hello {candidate_name}, welcome to the interview."
            await self._speak_and_send(opening)
            self.conversation_manager.add_assistant_message(opening)
            
            await self._conduct_interview()
            
            closing = self.template.closing_statement or "Thank you for your time. We'll be in touch soon."
            await self._speak_and_send(closing)
            self.conversation_manager.add_assistant_message(closing)
            
            await self.end_interview()
            
            logger.info("Interview completed successfully")
        
        except Exception as e:
            logger.error(f"Error during interview: {e}")
            self.is_running = False
            raise
    
    async def _conduct_interview(self):
        for section in self.template.sections:
            if not self.is_running:
                break
            
            section_name = section.get("name", "Section")
            logger.info(f"Starting section: {section_name}")
            self.conversation_manager.set_section(section_name)
            
            questions = section.get("questions", [])
            
            for question_data in questions:
                if not self.is_running:
                    break
                
                question_text = question_data.get("text", "")
                dimension = question_data.get("dimension", "general")
                
                await self._ask_question(question_text, dimension)
                
                response = await self._get_candidate_response()
                
                if response:
                    self.conversation_manager.add_user_message(response)
                    
                    if self.rubric.validate_score(dimension, 3):
                        await self._assess_response_realtime(question_text, response, dimension)
                    
                    if self.question_generator.should_ask_follow_up(len(response), "normal"):
                        follow_up = await self.question_generator.generate_follow_up_question(
                            question_text,
                            response,
                            self.conversation_manager.get_history(limit=10)
                        )
                        await self._ask_question(follow_up, dimension)
                        
                        follow_up_response = await self._get_candidate_response()
                        if follow_up_response:
                            self.conversation_manager.add_user_message(follow_up_response)
                
                await asyncio.sleep(1)
    
    async def _ask_question(self, question: str, dimension: str):
        logger.info(f"Asking question: {question[:50]}...")
        await self._speak_and_send(question)
        self.conversation_manager.add_assistant_message(
            question,
            metadata={"type": "question", "dimension": dimension}
        )
    
    async def _get_candidate_response(self) -> Optional[str]:
        try:
            if self.enable_voice:
                response = await self._listen_for_response()
                return response
            elif self.enable_text:
                logger.info("Waiting for text response...")
                await asyncio.sleep(5)
                return None
            
            return None
        
        except Exception as e:
            logger.error(f"Error getting candidate response: {e}")
            return None
    
    async def _listen_for_response(self) -> Optional[str]:
        try:
            logger.info("Listening for candidate response (3 minute timeout)...")
            
            audio_chunks = []
            silence_start = None
            start_time = datetime.now()
            max_wait_seconds = 180  # 3 minutes
            accumulated_transcript = ""
            
            async for audio_chunk in self.platform.get_audio_stream():
                # Check if 3 minutes have elapsed
                elapsed = (datetime.now() - start_time).total_seconds()
                if elapsed > max_wait_seconds:
                    logger.info("3 minute timeout reached")
                    break
                
                if not audio_chunk or len(audio_chunk) == 0:
                    if silence_start is None:
                        silence_start = datetime.now()
                    elif (datetime.now() - silence_start).seconds > self.silence_timeout:
                        # Check accumulated transcript for skip keywords
                        if accumulated_transcript:
                            lower_transcript = accumulated_transcript.lower()
                            if any(keyword in lower_transcript for keyword in ['pass', 'next question', 'skip', 'move on']):
                                logger.info("Candidate requested to skip question")
                                return accumulated_transcript
                        break
                else:
                    silence_start = None
                    audio_chunks.append(audio_chunk)
                    
                    # Periodically transcribe to check for skip keywords
                    if len(audio_chunks) % 20 == 0 and self.speech_to_text:
                        try:
                            combined_audio = b''.join(audio_chunks)
                            partial_transcript = self.speech_to_text.transcribe_sync(combined_audio)
                            if partial_transcript:
                                accumulated_transcript = partial_transcript
                                lower_transcript = partial_transcript.lower()
                                # Check for skip keywords
                                if any(keyword in lower_transcript for keyword in ['pass', 'next question', 'skip', 'move on']):
                                    logger.info(f"Detected skip keyword in: {partial_transcript[:50]}...")
                                    return partial_transcript
                        except:
                            pass
                
                # Safety limit
                if len(audio_chunks) > 500:
                    break
            
            if audio_chunks and self.speech_to_text:
                combined_audio = b''.join(audio_chunks)
                transcript = self.speech_to_text.transcribe_sync(combined_audio)
                logger.info(f"Transcribed response: {transcript[:50]}...")
                return transcript
            
            return accumulated_transcript if accumulated_transcript else None
        
        except Exception as e:
            logger.error(f"Error listening for response: {e}")
            return None
    
    async def _speak_and_send(self, text: str):
        try:
            if self.enable_text:
                await self.platform.send_message(text)
            
            if self.enable_voice and self.text_to_speech:
                audio_data = await self.text_to_speech.synthesize_speech(text)
                await self.platform.send_audio(audio_data)
        
        except Exception as e:
            logger.error(f"Error in speak_and_send: {e}")
    
    async def _assess_response_realtime(self, question: str, response: str, dimension: str):
        try:
            logger.info(f"Assessing response for dimension: {dimension}")
            score = await self.assessor.assess_response(question, response, dimension)
            logger.info(f"Real-time assessment: {dimension} = {score.score}/5")
        
        except Exception as e:
            logger.error(f"Error in real-time assessment: {e}")
    
    async def end_interview(self):
        try:
            self.is_running = False
            self.interview_end_time = datetime.now()
            
            await self.platform.leave_call()
            
            logger.info("Interview ended")
        
        except Exception as e:
            logger.error(f"Error ending interview: {e}")
    
    async def generate_final_assessment(self) -> Dict[str, Any]:
        try:
            logger.info("Generating final assessment...")
            
            conversation_history = self.conversation_manager.get_history()
            overall_assessment = await self.assessor.assess_overall(conversation_history)
            
            duration = None
            if self.interview_start_time and self.interview_end_time:
                duration = (self.interview_end_time - self.interview_start_time).seconds
            
            return {
                "candidate_name": self.candidate_name,
                "position": self.template.position,
                "interview_date": self.interview_start_time.isoformat() if self.interview_start_time else None,
                "duration_seconds": duration,
                "overall_assessment": overall_assessment,
                "conversation_summary": self.conversation_manager.get_conversation_summary(),
                "transcript": self.conversation_manager.export_transcript()
            }
        
        except Exception as e:
            logger.error(f"Error generating final assessment: {e}")
            raise
    
    def handle_edge_case(self, case_type: str) -> str:
        edge_case_responses = {
            "silence": "I notice you might need a moment. Take your time, and let me know when you're ready to continue.",
            "off_topic": "That's interesting, but let's try to focus on the question at hand. Could you address the specific question I asked?",
            "technical_difficulty": "It seems we're experiencing some technical difficulties. Let me know if you can hear me clearly.",
            "unclear_response": "I want to make sure I understand your answer correctly. Could you clarify what you meant?",
            "too_brief": "Thank you for that answer. Could you elaborate a bit more on your thought process?"
        }
        
        return edge_case_responses.get(case_type, "Let's continue with the interview.")
    
    def get_interview_status(self) -> Dict[str, Any]:
        return {
            "is_running": self.is_running,
            "candidate_name": self.candidate_name,
            "start_time": self.interview_start_time.isoformat() if self.interview_start_time else None,
            "elapsed_time": (datetime.now() - self.interview_start_time).seconds if self.interview_start_time else 0,
            "current_section": self.conversation_manager.current_section,
            "total_turns": len(self.conversation_manager.conversation_history)
        }
