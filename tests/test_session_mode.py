"""Tests for session mode module."""
import pytest
from src.session_mode import SessionMode, SessionModeManager
from src.config.presets import PRESETS, get_preset, get_all_presets, list_modes


class TestPresets:
    """Tests for preset configuration functions."""

    def test_get_preset_valid(self):
        """Test getting a valid preset."""
        preset = get_preset("business")
        
        assert preset is not None
        assert preset["name"] == "Business"
        assert "system_prompt" in preset

    def test_get_preset_invalid(self):
        """Test getting an invalid preset returns None."""
        preset = get_preset("nonexistent")
        
        assert preset is None

    def test_get_preset_case_insensitive(self):
        """Test preset lookup is case insensitive."""
        preset = get_preset("BUSINESS")
        
        assert preset is not None

    def test_get_all_presets(self):
        """Test getting all presets."""
        all_presets = get_all_presets()
        
        assert isinstance(all_presets, dict)
        assert len(all_presets) >= 6  # At least 6 presets defined
        assert "business" in all_presets

    def test_list_modes(self):
        """Test listing all available modes."""
        modes = list_modes()
        
        assert isinstance(modes, list)
        assert "business" in modes
        assert "debate" in modes


class TestSessionMode:
    """Tests for SessionMode dataclass."""

    def test_session_mode_creation(self):
        """Test creating a SessionMode."""
        mode = SessionMode(
            mode_name="business",
            emoji="💼",
            system_prompt="Test prompt",
            tone="professional",
            detail_level="medium",
            response_style="analytical"
        )
        
        assert mode.mode_name == "business"
        assert mode.emoji == "💼"
        assert mode.system_prompt == "Test prompt"


class TestSessionModeManager:
    """Tests for SessionModeManager class."""

    def test_initialization(self):
        """Test manager initialization with default mode."""
        manager = SessionModeManager()
        
        assert manager.current_mode is not None
        assert manager.current_mode.mode_name == "business"

    def test_initialization_custom_default(self):
        """Test initialization with custom default mode."""
        manager = SessionModeManager(default_mode="debate")
        
        assert manager.current_mode.mode_name == "debate"

    def test_load_mode_valid(self):
        """Test loading a valid mode."""
        manager = SessionModeManager()
        mode = manager.load_mode("learning")
        
        assert mode.mode_name == "Learning"
        assert mode.emoji == "📚"

    def test_load_mode_invalid(self):
        """Test loading an invalid mode raises ValueError."""
        manager = SessionModeManager()
        
        with pytest.raises(ValueError) as exc_info:
            manager.load_mode("invalid_mode")
        
        assert "Unknown mode" in str(exc_info.value)
        assert "Available modes" in str(exc_info.value)

    def test_set_mode(self):
        """Test setting a new mode."""
        manager = SessionModeManager()
        new_mode = manager.set_mode("brainstorm")
        
        assert new_mode.mode_name == "Brainstorm"
        assert manager.current_mode.mode_name == "Brainstorm"

    def test_get_current_mode(self):
        """Test getting current mode."""
        manager = SessionModeManager()
        mode = manager.get_current_mode()
        
        assert mode is not None

    def test_get_system_prompt(self):
        """Test getting system prompt for current mode."""
        manager = SessionModeManager()
        prompt = manager.get_system_prompt()
        
        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_parse_mode_from_speech_business(self):
        """Test parsing business mode from speech."""
        result = SessionModeManager.parse_mode_from_speech(
            "Let's have a business discussion"
        )
        
        assert result == "business"

    def test_parse_mode_from_speech_debate(self):
        """Test parsing debate mode from speech."""
        result = SessionModeManager.parse_mode_from_speech(
            "I want to debate this topic"
        )
        
        assert result == "debate"

    def test_parse_mode_from_speech_chinese(self):
        """Test parsing mode from Chinese speech."""
        result = SessionModeManager.parse_mode_from_speech(
            "我们来讨论商业问题"
        )
        
        assert result == "business"

    def test_parse_mode_from_speech_no_match(self):
        """Test parsing with no matching mode."""
        result = SessionModeManager.parse_mode_from_speech(
            "Hello, how are you?"
        )
        
        assert result is None

    def test_get_available_modes(self):
        """Test getting list of available modes."""
        manager = SessionModeManager()
        modes = manager.get_available_modes()
        
        assert isinstance(modes, list)
        assert len(modes) >= 6
