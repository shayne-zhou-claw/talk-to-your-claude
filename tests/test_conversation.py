"""Tests for conversation module."""
import pytest
from src.conversation import (
    ConversationManager,
    ConversationSummary,
    Message,
)


class TestMessage:
    """Tests for Message dataclass."""

    def test_message_creation(self):
        """Test creating a message."""
        msg = Message(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.timestamp is not None


class TestConversationManager:
    """Tests for ConversationManager class."""

    def test_initialization(self):
        """Test manager initializes with empty messages."""
        manager = ConversationManager()
        assert manager.messages == []
        assert manager.summary is None

    def test_add_message(self):
        """Test adding messages to conversation."""
        manager = ConversationManager()
        manager.add_message("user", "Hello Claude")
        manager.add_message("assistant", "Hello! How can I help?")
        
        assert len(manager.messages) == 2
        assert manager.messages[0].role == "user"
        assert manager.messages[1].role == "assistant"

    def test_get_history(self):
        """Test retrieving conversation history."""
        manager = ConversationManager()
        manager.add_message("user", "Test message")
        
        history = manager.get_history()
        
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Test message"
        assert "timestamp" in history[0]

    def test_clear_conversation(self):
        """Test clearing conversation history."""
        manager = ConversationManager()
        manager.add_message("user", "Test")
        manager.clear()
        
        assert len(manager.messages) == 0
        assert manager.summary is None

    def test_generate_summary_empty(self):
        """Test summary generation with empty conversation."""
        manager = ConversationManager()
        summary = manager.generate_summary()
        
        assert summary.user_points == []
        assert summary.claude_points == []
        assert summary.alignment == "unknown"

    def test_generate_summary_with_messages(self):
        """Test summary generation with messages."""
        manager = ConversationManager()
        manager.add_message("user", "I think we should focus on user growth")
        manager.add_message("assistant", "I agree, user growth is important for the business")
        manager.add_message("user", "Good idea, let's discuss the plan")
        
        summary = manager.generate_summary()
        
        assert len(summary.user_points) > 0
        assert len(summary.claude_points) > 0

    def test_alignment_detection_agreement(self):
        """Test alignment detection when parties agree."""
        manager = ConversationManager()
        manager.add_message("user", "I agree with your approach")
        manager.add_message("assistant", "Great!")
        
        summary = manager.generate_summary()
        
        assert summary.alignment == "aligned"

    def test_alignment_detection_conflict(self):
        """Test conflict detection."""
        manager = ConversationManager()
        manager.add_message("user", "But I think we should do it differently")
        manager.add_message("assistant", "However, I believe my approach is better")
        
        summary = manager.generate_summary()
        
        assert len(summary.conflicts) > 0

    def test_next_steps_generation(self):
        """Test next steps are generated."""
        manager = ConversationManager()
        manager.add_message("user", "I agree")
        manager.add_message("assistant", "Let's proceed")
        
        summary = manager.generate_summary()
        
        assert len(summary.next_steps) > 0

    def test_get_summary_text(self):
        """Test formatted summary text output."""
        manager = ConversationManager()
        manager.add_message("user", "Test message about important goals")
        
        summary_text = manager.get_summary_text()
        
        assert "对话总结" in summary_text
        assert "用户观点" in summary_text


class TestConversationSummary:
    """Tests for ConversationSummary dataclass."""

    def test_default_values(self):
        """Test default values for summary."""
        summary = ConversationSummary()
        
        assert summary.user_points == []
        assert summary.claude_points == []
        assert summary.alignment == "unknown"
        assert summary.conflicts == []
        assert summary.next_steps == []
        assert summary.generated_at is not None
