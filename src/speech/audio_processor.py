import wave
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from pydub import AudioSegment
from loguru import logger

class AudioProcessor:
    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        self.sample_rate = sample_rate
        self.channels = channels

    def convert_to_wav(self, input_file: str, output_file: Optional[str] = None) -> str:
        try:
            input_path = Path(input_file)
            if output_file is None:
                output_file = str(input_path.with_suffix('.wav'))
            
            audio = AudioSegment.from_file(input_file)
            audio = audio.set_frame_rate(self.sample_rate)
            audio = audio.set_channels(self.channels)
            audio = audio.set_sample_width(2)
            
            audio.export(output_file, format='wav')
            logger.info(f"Converted {input_file} to {output_file}")
            
            return output_file
        
        except Exception as e:
            logger.error(f"Error converting audio file: {e}")
            raise

    def split_audio_by_silence(self, audio_file: str, min_silence_len: int = 1000, silence_thresh: int = -40) -> list:
        try:
            audio = AudioSegment.from_file(audio_file)
            
            from pydub.silence import split_on_silence
            chunks = split_on_silence(
                audio,
                min_silence_len=min_silence_len,
                silence_thresh=silence_thresh,
                keep_silence=500
            )
            
            logger.info(f"Split audio into {len(chunks)} chunks")
            return chunks
        
        except Exception as e:
            logger.error(f"Error splitting audio by silence: {e}")
            raise

    def normalize_audio(self, audio_file: str, output_file: Optional[str] = None) -> str:
        try:
            audio = AudioSegment.from_file(audio_file)
            
            normalized_audio = audio.normalize()
            
            if output_file is None:
                output_file = audio_file
            
            normalized_audio.export(output_file, format='wav')
            logger.info(f"Normalized audio saved to {output_file}")
            
            return output_file
        
        except Exception as e:
            logger.error(f"Error normalizing audio: {e}")
            raise

    def get_audio_duration(self, audio_file: str) -> float:
        try:
            audio = AudioSegment.from_file(audio_file)
            duration_seconds = len(audio) / 1000.0
            return duration_seconds
        
        except Exception as e:
            logger.error(f"Error getting audio duration: {e}")
            raise

    def merge_audio_files(self, audio_files: list, output_file: str) -> str:
        try:
            combined = AudioSegment.empty()
            
            for audio_file in audio_files:
                audio = AudioSegment.from_file(audio_file)
                combined += audio
            
            combined.export(output_file, format='wav')
            logger.info(f"Merged {len(audio_files)} audio files into {output_file}")
            
            return output_file
        
        except Exception as e:
            logger.error(f"Error merging audio files: {e}")
            raise

    def extract_audio_segment(self, audio_file: str, start_ms: int, end_ms: int, output_file: str) -> str:
        try:
            audio = AudioSegment.from_file(audio_file)
            segment = audio[start_ms:end_ms]
            segment.export(output_file, format='wav')
            logger.info(f"Extracted segment from {start_ms}ms to {end_ms}ms")
            
            return output_file
        
        except Exception as e:
            logger.error(f"Error extracting audio segment: {e}")
            raise

    def read_wav_file(self, wav_file: str) -> Tuple[np.ndarray, int]:
        try:
            with wave.open(wav_file, 'rb') as wf:
                sample_rate = wf.getframerate()
                frames = wf.readframes(wf.getnframes())
                audio_data = np.frombuffer(frames, dtype=np.int16)
            
            return audio_data, sample_rate
        
        except Exception as e:
            logger.error(f"Error reading WAV file: {e}")
            raise
