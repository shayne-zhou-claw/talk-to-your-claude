# Architecture

## Overview

Talk to Your Claude is a CLI tool with a simple linear pipeline:

```
Microphone → Whisper (STT) → Claude API → pyttsx3 (TTS) → Speaker
```

All processing is local except for the Claude API call via the OpenClaw session manager.

## Module Map

| Module | File | Responsibility |
|--------|------|----------------|
| Entry point | `src/main.py` | CLI args, main loop, orchestration |
| Speech-to-Text | `src/stt.py` | Mic recording → Whisper transcription |
| Text-to-Speech | `src/tts.py` | Text → pyttsx3 speech output |
| Session manager | `src/claude_session.py` | Create/send messages via OpenClaw API |
| Mode manager | `src/session_mode.py` | Parse mode from speech, load presets |
| Conversation | `src/conversation.py` | Message history + summary generation |
| Presets | `src/config/presets.py` | Mode definitions (prompts, tone, style) |

## Data Flow

```
main.py
├── SpeechToText.listen()        # record audio, transcribe with Whisper
├── SessionModeManager           # detect and manage conversation mode
├── SessionManager               # create Claude session with system prompt
├── ConversationManager          # track message history
│   └── add_message()
├── session.send_message()       # call Claude API
└── TextToSpeech.speak()         # read response aloud
```

## Key Design Decisions

**Single-mode sessions** — The conversation mode is set at the start and does not change. This keeps the system prompt stable, which produces more consistent Claude behavior over a long conversation.

**Local Whisper** — Audio is never sent to an external STT service. This avoids latency from a round-trip to a cloud API and keeps the conversation private.

**pyttsx3 over cloud TTS** — Uses macOS built-in voices (no API key, no network call). Trade-off: voices are less natural than cloud alternatives.

**In-memory history** — Conversation history is kept in memory and printed at the end. No persistence between sessions. This keeps the tool simple; extending to file-based storage is straightforward.

**OpenClaw for Claude sessions** — The tool uses the OpenClaw Python API instead of the Anthropic SDK directly. This enables session management without requiring an explicit API key configuration.

## Adding a New Mode

1. Add an entry to `src/config/presets.py`:

```python
PRESETS["my_mode"] = {
    "name": "My Mode",
    "emoji": "🔧",
    "system_prompt": "You are ...",
    "tone": "...",
    "detail_level": "medium",
    "response_style": "...",
}
```

2. Add the mode name to the `--mode` choices in `src/main.py`.

3. Optionally add detection keywords in `SessionModeManager.parse_mode_from_speech()`.

## Testing

```bash
uv run pytest
```

Use `--test-mode` when running manually to skip microphone access and Claude API calls.
