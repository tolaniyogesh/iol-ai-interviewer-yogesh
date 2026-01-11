import asyncio
from typing import Optional, AsyncIterator
import azure.cognitiveservices.speech as speechsdk
from loguru import logger

class AzureSpeechToText:
    def __init__(self, subscription_key: str, region: str, language: str = "en-US"):
        self.subscription_key = subscription_key
        self.region = region
        self.language = language
        
        speech_config = speechsdk.SpeechConfig(
            subscription=self.subscription_key,
            region=self.region
        )
        speech_config.speech_recognition_language = self.language
        
        self.speech_config = speech_config

    async def transcribe_audio_file(self, audio_file_path: str) -> str:
        try:
            audio_config = speechsdk.audio.AudioConfig(filename=audio_file_path)
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            result = speech_recognizer.recognize_once()
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                logger.info(f"Transcribed: {result.text[:50]}...")
                return result.text
            elif result.reason == speechsdk.ResultReason.NoMatch:
                logger.warning(f"No speech could be recognized. NoMatch details: {result.no_match_details}")
                return ""
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation = result.cancellation_details
                logger.error(f"Speech recognition canceled: {cancellation.reason}")
                if cancellation.reason == speechsdk.CancellationReason.Error:
                    logger.error(f"Error details: {cancellation.error_details}")
                return ""
            else:
                logger.warning(f"Unexpected result reason: {result.reason}")
            
            return ""
        
        except Exception as e:
            logger.error(f"Error transcribing audio file: {e}")
            raise

    async def transcribe_stream(self, audio_stream: AsyncIterator[bytes]) -> AsyncIterator[str]:
        try:
            stream = speechsdk.audio.PushAudioInputStream()
            audio_config = speechsdk.audio.AudioConfig(stream=stream)
            
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            done = False
            
            def recognized_cb(evt):
                nonlocal done
                if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    logger.info(f"Recognized: {evt.result.text}")
            
            def stop_cb(evt):
                nonlocal done
                done = True
            
            speech_recognizer.recognized.connect(recognized_cb)
            speech_recognizer.session_stopped.connect(stop_cb)
            speech_recognizer.canceled.connect(stop_cb)
            
            speech_recognizer.start_continuous_recognition()
            
            async for chunk in audio_stream:
                stream.write(chunk)
                await asyncio.sleep(0.01)
            
            stream.close()
            speech_recognizer.stop_continuous_recognition()
            
        except Exception as e:
            logger.error(f"Error in streaming transcription: {e}")
            raise

    def transcribe_sync(self, audio_content: bytes) -> str:
        try:
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
                tmp_file.write(audio_content)
                tmp_path = tmp_file.name
            
            try:
                audio_config = speechsdk.audio.AudioConfig(filename=tmp_path)
                speech_recognizer = speechsdk.SpeechRecognizer(
                    speech_config=self.speech_config,
                    audio_config=audio_config
                )
                
                result = speech_recognizer.recognize_once()
                
                if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    return result.text
                return ""
            finally:
                os.unlink(tmp_path)
        
        except Exception as e:
            logger.error(f"Error in sync transcription: {e}")
            raise
