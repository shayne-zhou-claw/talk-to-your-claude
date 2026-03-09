"""Session mode management module."""
from dataclasses import dataclass

from src.config.presets import PRESETS, get_preset


@dataclass
class SessionMode:
    """Represents a conversation mode configuration."""
    mode_name: str
    emoji: str
    system_prompt: str
    tone: str
    detail_level: str
    response_style: str


class SessionModeManager:
    """Manages conversation mode configurations."""

    def __init__(self, default_mode: str = "business"):
        """Initialize with default mode.
        
        Args:
            default_mode: Default conversation mode
        """
        self.current_mode = self.load_mode(default_mode)

    def load_mode(self, mode_name: str) -> SessionMode:
        """Load a preset mode.
        
        Args:
            mode_name: Name of the mode to load
            
        Returns:
            SessionMode object
            
        Raises:
            ValueError: If mode not found
        """
        preset = get_preset(mode_name)
        if not preset:
            available = ", ".join(PRESETS.keys())
            raise ValueError(
                f"Unknown mode: {mode_name}. Available modes: {available}"
            )

        return SessionMode(
            mode_name=preset["name"],
            emoji=preset["emoji"],
            system_prompt=preset["system_prompt"],
            tone=preset["tone"],
            detail_level=preset["detail_level"],
            response_style=preset["response_style"],
        )

    def set_mode(self, mode_name: str) -> SessionMode:
        """Set current conversation mode.
        
        Args:
            mode_name: Name of the mode to set
            
        Returns:
            The new SessionMode
        """
        self.current_mode = self.load_mode(mode_name)
        return self.current_mode

    def get_current_mode(self) -> SessionMode:
        """Get current session mode."""
        return self.current_mode

    def get_system_prompt(self) -> str:
        """Get the system prompt for current mode."""
        return self.current_mode.system_prompt

    @staticmethod
    def parse_mode_from_speech(speech: str) -> str | None:
        """Parse mode from user speech.
        
        Args:
            speech: User's spoken words
            
        Returns:
            Mode name if detected, None otherwise
        """
        speech_lower = speech.lower()

        mode_keywords = {
            "business": ["business", "商业", "商务", "work", "工作"],
            "debate": ["debate", "辩论", "argue", "讨论"],
            "emotional_support": ["emotional", "情感", "support", "支持", "feel", "感觉"],
            "learning": ["learn", "学习", "teach", "教", "explain"],
            "brainstorm": ["brainstorm", "头脑风暴", "idea", "想法", "创意"],
            "problem_solving": ["problem", "问题", "solve", "解决", "fix"],
        }

        for mode, keywords in mode_keywords.items():
            if any(kw in speech_lower for kw in keywords):
                return mode

        return None

    def get_available_modes(self) -> list[str]:
        """Get list of available mode names."""
        return list(PRESETS.keys())
