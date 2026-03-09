"""Text-to-Speech module using pyttsx3."""
import threading

import pyttsx3


class TextToSpeech:
    """Handles text-to-speech synthesis."""

    def __init__(
        self,
        rate: int = 200,
        volume: float = 1.0,
        voice_id: str | None = None
    ):
        """Initialize TTS engine.
        
        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
            voice_id: Specific voice ID to use
        """
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", volume)

        if voice_id:
            self.engine.setProperty("voice", voice_id)
        else:
            voices = self.engine.getProperty("voices")
            if voices:
                self.engine.setProperty("voice", voices[0].id)

    def speak(self, text: str, blocking: bool = True) -> None:
        """Speak the given text.
        
        Args:
            text: Text to speak
            blocking: If True, wait for speech to complete
        """
        if blocking:
            self.engine.say(text)
            self.engine.runAndWait()
        else:
            thread = threading.Thread(target=self._speak_async, args=(text,))
            thread.start()

    def _speak_async(self, text: str) -> None:
        """Speak text asynchronously."""
        self.engine.say(text)
        self.engine.runAndWait()

    def stop(self) -> None:
        """Stop current speech."""
        self.engine.stop()

    def get_voices(self) -> list:
        """Get available voices."""
        return self.engine.getProperty("voices")

    def __del__(self):
        """Cleanup on deletion."""
        try:
            self.engine.stop()
        except Exception:
            pass
