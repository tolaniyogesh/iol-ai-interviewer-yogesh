import asyncio
from typing import Optional
import azure.cognitiveservices.speech as speechsdk
from loguru import logger

class AzureTextToSpeech:
    def __init__(self, subscription_key: str, region: str, language: str = "en-US", voice_name: str = "en-US-JennyNeural"):
        self.subscription_key = subscription_key
        self.region = region
        self.language = language
        self.voice_name = voice_name
        
        speech_config = speechsdk.SpeechConfig(
            subscription=self.subscription_key,
            region=self.region
        )
        speech_config.speech_synthesis_voice_name = self.voice_name
        
        self.speech_config = speech_config

    async def synthesize_speech(self, text: str, output_file: Optional[str] = None) -> bytes:
        try:
            if output_file:
                audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)
            else:
                audio_config = None
            
            speech_synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                speech_synthesizer.speak_text,
                text
            )
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                logger.info(f"Speech synthesized successfully")
                if output_file:
                    logger.info(f"Audio saved to: {output_file}")
                return result.audio_data
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation = result.cancellation_details
                logger.error(f"Speech synthesis canceled: {cancellation.reason}")
                if cancellation.reason == speechsdk.CancellationReason.Error:
                    logger.error(f"Error details: {cancellation.error_details}")
                raise Exception(f"Speech synthesis failed: {cancellation.error_details}")
            
            return b''
        
        except Exception as e:
            logger.error(f"Error synthesizing speech: {e}")
            raise

    def synthesize_speech_sync(self, text: str, output_file: Optional[str] = None) -> bytes:
        try:
            if output_file:
                audio_config = speechsdk.audio.AudioOutputConfig(filename=output_file)
            else:
                audio_config = None
            
            speech_synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            result = speech_synthesizer.speak_text(text)
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                logger.info(f"Speech synthesized successfully")
                return result.audio_data
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation = result.cancellation_details
                logger.error(f"Speech synthesis canceled: {cancellation.reason}")
                raise Exception(f"Speech synthesis failed")
            
            return b''
        
        except Exception as e:
            logger.error(f"Error in sync speech synthesis: {e}")
            raise

    def set_voice_parameters(self, voice_name: str):
        self.voice_name = voice_name
        self.speech_config.speech_synthesis_voice_name = voice_name
