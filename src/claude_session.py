"""Claude Session management using OpenClaw API."""
from dataclasses import dataclass, field
from datetime import datetime

from openclaw import OpenClaw


@dataclass
class Message:
    """Represents a message in the conversation."""
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ClaudeSession:
    """Manages a Claude conversation session."""
    session_id: str | None = None
    messages: list[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    mode: str = "business"

    def __post_init__(self):
        """Initialize OpenClaw client."""
        self.client = OpenClaw()

    def create(self, system_prompt: str | None = None) -> str:
        """Create a new Claude session.
        
        Args:
            system_prompt: Optional system prompt to configure Claude
            
        Returns:
            Session ID
        """
        session_config = {}
        if system_prompt:
            session_config["system_prompt"] = system_prompt

        result = self.client.sessions_create(
            model="claude-sonnet-4-20250514",
            **session_config
        )
        self.session_id = result["session_id"]
        return self.session_id

    def send_message(self, content: str) -> str:
        """Send a message to Claude and get response.
        
        Args:
            content: Message content
            
        Returns:
            Claude's response text
        """
        if not self.session_id:
            raise RuntimeError("Session not created. Call create() first.")

        user_msg = Message(role="user", content=content)
        self.messages.append(user_msg)

        result = self.client.sessions_send(
            session_id=self.session_id,
            message=content
        )

        assistant_msg = Message(
            role="assistant",
            content=result.get("message", {}).get("content", "")
        )
        self.messages.append(assistant_msg)

        return assistant_msg.content

    def get_history(self) -> list[dict]:
        """Get conversation history.
        
        Returns:
            List of message dicts with role and content
        """
        return [
            {"role": msg.role, "content": msg.content, "timestamp": msg.timestamp.isoformat()}
            for msg in self.messages
        ]

    def clear(self) -> None:
        """Clear conversation history."""
        self.messages.clear()

    def is_active(self) -> bool:
        """Check if session is active."""
        return self.session_id is not None


class SessionManager:
    """Manages multiple Claude sessions."""

    def __init__(self):
        """Initialize session manager."""
        self.sessions: dict[str, ClaudeSession] = {}
        self.active_session: ClaudeSession | None = None

    def create_session(
        self,
        mode: str = "business",
        system_prompt: str | None = None
    ) -> ClaudeSession:
        """Create a new session.
        
        Args:
            mode: Conversation mode
            system_prompt: Optional system prompt
            
        Returns:
            New ClaudeSession
        """
        session = ClaudeSession(mode=mode)
        session.create(system_prompt)
        self.sessions[session.session_id] = session
        self.active_session = session
        return session

    def get_active_session(self) -> ClaudeSession | None:
        """Get the active session."""
        return self.active_session

    def switch_session(self, session_id: str) -> ClaudeSession | None:
        """Switch to a different session.
        
        Args:
            session_id: Session ID to switch to
            
        Returns:
            The session if found
        """
        session = self.sessions.get(session_id)
        if session:
            self.active_session = session
        return session

    def close_session(self, session_id: str) -> None:
        """Close and remove a session.
        
        Args:
            session_id: Session ID to close
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            if self.active_session and self.active_session.session_id == session_id:
                self.active_session = None

    def list_sessions(self) -> list[str]:
        """List all session IDs."""
        return list(self.sessions.keys())
