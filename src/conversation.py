"""Conversation history management and summary generation."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Message:
    """Represents a single message in the conversation."""
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ConversationSummary:
    """Summary of the conversation."""
    user_points: list[str] = field(default_factory=list)
    claude_points: list[str] = field(default_factory=list)
    alignment: str = "unknown"
    conflicts: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)


class ConversationManager:
    """Manages conversation history and generates summaries."""

    def __init__(self):
        """Initialize conversation manager."""
        self.messages: list[Message] = []
        self.summary: ConversationSummary | None = None

    def add_message(self, role: str, content: str) -> None:
        """Add a message to the conversation.
        
        Args:
            role: Message role (user/assistant)
            content: Message content
        """
        self.messages.append(Message(role=role, content=content))
        self.summary = None

    def get_history(self) -> list[dict]:
        """Get conversation history.
        
        Returns:
            List of message dicts
        """
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in self.messages
        ]

    def clear(self) -> None:
        """Clear conversation history."""
        self.messages.clear()
        self.summary = None

    def generate_summary(self) -> ConversationSummary:
        """Generate a summary of the conversation.
        
        Returns:
            ConversationSummary object
        """
        if self.messages:
            self.summary = self._generate_summary_from_messages()
        return self.summary or ConversationSummary()

    def _generate_summary_from_messages(self) -> ConversationSummary:
        """Generate summary from current messages.
        
        This is a simple rule-based summary. For more accurate results,
        you could use Claude to analyze the conversation.
        """
        user_messages = [m.content for m in self.messages if m.role == "user"]
        assistant_messages = [m.content for m in self.messages if m.role == "assistant"]
        
        user_points = self._extract_key_points(user_messages)
        claude_points = self._extract_key_points(assistant_messages)
        
        alignment, conflicts = self._detect_alignment_and_conflicts(
            user_messages, assistant_messages
        )
        
        next_steps = self._generate_next_steps(alignment, conflicts)
        
        return ConversationSummary(
            user_points=user_points,
            claude_points=claude_points,
            alignment=alignment,
            conflicts=conflicts,
            next_steps=next_steps,
        )

    def _extract_key_points(self, messages: list[str]) -> list[str]:
        """Extract key points from messages.
        
        Args:
            messages: List of message contents
            
        Returns:
            List of key points (max 5)
        """
        if not messages:
            return []
        
        all_text = " ".join(messages)
        
        sentences = all_text.replace("!", ".").replace("?", ".").split(".")
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        key_points = []
        for sent in sentences[:5]:
            if any(word in sent.lower() for word in ["think", "believe", "important", "should", "need", "want", "goal", "plan"]):
                key_points.append(sent.strip())
        
        return key_points[:5] if key_points else sentences[:3]

    def _detect_alignment_and_conflicts(
        self,
        user_msgs: list[str],
        assistant_msgs: list[str]
    ) -> tuple[str, list[str]]:
        """Detect alignment and conflicts between user and Claude.
        
        Args:
            user_msgs: User messages
            assistant_msgs: Assistant messages
            
        Returns:
            Tuple of (alignment status, list of conflicts)
        """
        if not user_msgs or not assistant_msgs:
            return "unknown", []
        
        alignment_indicators = ["agree", "good idea", "makes sense", "同意", "好的"]
        conflict_indicators = ["but", "however", "disagree", "different", "但是", "不同"]
        
        last_user = user_msgs[-1].lower()
        last_assistant = assistant_msgs[-1].lower()
        
        alignment = "unknown"
        for ind in alignment_indicators:
            if ind in last_user or ind in last_assistant:
                alignment = "aligned"
                break
        
        conflicts = []
        for ind in conflict_indicators:
            if ind in last_user or ind in last_assistant:
                conflicts.append(f"Potential disagreement on approach")
                break
        
        return alignment, conflicts[:2]

    def _generate_next_steps(
        self,
        alignment: str,
        conflicts: list[str]
    ) -> list[str]:
        """Generate suggested next steps.
        
        Args:
            alignment: Alignment status
            conflicts: List of conflicts
            
        Returns:
            List of suggested next steps
        """
        next_steps = []
        
        if alignment == "aligned":
            next_steps.append("继续推进共识的方向")
        
        if conflicts:
            next_steps.append("进一步讨论分歧点")
        
        next_steps.append("总结本次对话要点")
        
        return next_steps

    def get_summary_text(self) -> str:
        """Get summary as formatted text.
        
        Returns:
            Formatted summary string
        """
        if not self.summary:
            self.generate_summary()
        
        s = self.summary
        lines = [
            "📝 对话总结",
            "",
            "【用户观点】",
            *[f"  • {p}" for p in s.user_points] or ["  (无)"],
            "",
            "【Claude观点】",
            *[f"  • {p}" for p in s.claude_points] or ["  (无)"],
            "",
            f"【对齐状态】: {s.alignment}",
            "",
            "【冲突点】",
            *[f"  • {c}" for c in s.conflicts] or ["  (无)"],
            "",
            "【后续计划】",
            *[f"  • {n}" for n in s.next_steps] or ["  (无)"],
        ]
        
        return "\n".join(lines)
