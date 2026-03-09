"""Speech-to-Text module using Whisper."""
from pathlib import Path

import numpy as np
import sounddevice as sd
import whisper


class SpeechToText:
    """Handles microphone input and Whisper transcription."""

    def __init__(self, model_name: str = "base", sample_rate: int = 16000):
        """Initialize Whisper model.
        
        Args:
            model_name: Whisper model size (tiny, base, small, medium, large)
            sample_rate: Audio sample rate (default 16000 for Whisper)
        """
        self.model = whisper.load_model(model_name)
        self.sample_rate = sample_rate

    def listen(self, duration: float = 5.0) -> str:
        """Listen to microphone and transcribe audio.
        
        Args:
            duration: Maximum recording duration in seconds
            
        Returns:
            Transcribed text
        """
        print(f"Listening... (max {duration}s)")

        audio_data = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()

        audio_np = audio_data.flatten()

        if audio_np.max() < 0.01:
            return ""

        result = self.model.transcribe(audio_np, language="en")
        return result["text"].strip()

    def transcribe_audio(self, audio_path: Path | str) -> str:
        """Transcribe an existing audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        result = self.model.transcribe(str(audio_path), language="en")
        return result["text"].strip()
