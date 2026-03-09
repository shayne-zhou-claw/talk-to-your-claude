# Talk to Your Claude

A real-time voice dialogue tool that lets you have spoken conversations with Claude AI. Uses Whisper for speech recognition and pyttsx3 for text-to-speech on macOS.

## Features

- Real-time voice input via microphone
- Whisper-powered speech-to-text (runs locally)
- Text-to-speech responses using macOS built-in voices
- Multiple conversation modes (Business, Debate, Learning, etc.)
- Automatic mode detection from speech
- Conversation history and summary generation

## Quick Start

### Prerequisites

- macOS (uses pyttsx3 with macOS voices)
- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Microphone access

### Install

```bash
git clone https://github.com/YOUR_USERNAME/talk-to-your-claude.git
cd talk-to-your-claude
uv sync
```

### Run

```bash
uv run python -m src.main
```

Or with a specific mode:

```bash
uv run python -m src.main --mode debate
```

Test without microphone or Claude session:

```bash
uv run python -m src.main --test-mode
```

## Documentation

- [Usage Guide](docs/usage.md) — full CLI options, modes, and conversation flow
- [Architecture](docs/architecture.md) — module overview and design decisions

## Conversation Modes

| Mode | Use Case |
|------|----------|
| `business` | Business strategy and idea validation |
| `debate` | Structured argumentation |
| `emotional_support` | Empathetic listening |
| `learning` | Teaching and explanation |
| `brainstorm` | Creative idea generation |
| `problem_solving` | Practical problem resolution |

## Development

```bash
# Run tests
uv run pytest

# Lint
uv run ruff check .
```
