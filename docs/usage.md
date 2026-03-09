# Usage Guide

## Starting a Conversation

Run the tool from the project root:

```bash
uv run python -m src.main
```

On startup, the tool will:
1. Load the Whisper model
2. Prompt you to speak your desired conversation mode
3. Create a Claude session with the appropriate system prompt
4. Enter the listening loop

## CLI Options

| Flag | Default | Description |
|------|---------|-------------|
| `--mode`, `-m` | `business` | Preset conversation mode |
| `--whisper-model` | `base` | Whisper model size (`tiny`, `base`, `small`, `medium`, `large`) |
| `--listen-duration` | `5.0` | Max mic recording time per turn (seconds) |
| `--tts-rate` | `200` | Speech rate for TTS output |
| `--test-mode` | off | Skip mic + Claude; useful for testing the loop |

### Examples

```bash
# Default business mode
uv run python -m src.main

# Debate mode with a larger Whisper model for better accuracy
uv run python -m src.main --mode debate --whisper-model small

# Longer listening window
uv run python -m src.main --listen-duration 10

# Dry run (no mic, no Claude API)
uv run python -m src.main --test-mode
```

## Conversation Flow

```
[startup] → speak mode (optional) → listening loop → speak → Claude responds → TTS reads reply → repeat
```

During the loop:

- **Speak normally** — Whisper transcribes, Claude responds, TTS reads the reply aloud.
- Say **"总结"** or **"summary"** — prints the conversation summary without ending the session.
- Say **"quit"**, **"exit"**, **"stop"**, or **"退出"** — ends the session and prints the full summary.
- Press **Ctrl+C** — interrupt the loop; summary is still printed.

## Conversation Modes

Modes configure Claude's system prompt, tone, and response style for the entire session.

### Auto-Detection

When the tool starts, it listens for 3 seconds. You can say something like:

- "Let's start a debate session"
- "I want business advice"
- "Help me brainstorm ideas"

It will detect keywords and set the mode automatically. If nothing is detected, it falls back to `--mode` (default: `business`).

### Mode Reference

**Business** (`business`)
- Tone: Professional, pragmatic
- Style: Analytical — focuses on feasibility and risk
- Use for: Validating ideas, strategic planning, market analysis

**Debate** (`debate`)
- Tone: Rational, sharp
- Style: Logical — finds weaknesses in your arguments
- Use for: Testing a position, structured argumentation

**Emotional Support** (`emotional_support`)
- Tone: Warm, supportive
- Style: Listening-first, encouraging
- Use for: Processing feelings, talking through personal challenges

**Learning** (`learning`)
- Tone: Patient, clear
- Style: Step-by-step explanation
- Use for: Understanding new concepts, getting tutored

**Brainstorm** (`brainstorm`)
- Tone: Open, creative
- Style: Fast responses, idea sparking
- Use for: Generating options, exploring possibilities

**Problem Solving** (`problem_solving`)
- Tone: Direct, pragmatic
- Style: Concrete solutions
- Use for: Debugging a situation, deciding between options

## Conversation Summary

At the end of every session, a summary is printed covering:

- User's key points
- Claude's key points
- Alignment (shared consensus)
- Conflicts (important disagreements)
- Next steps (if consensus was reached)

You can also trigger the summary mid-session by saying "总结" or "summary".

## Whisper Model Sizes

| Model | Speed | Accuracy | VRAM |
|-------|-------|----------|------|
| `tiny` | Fastest | Lowest | ~1 GB |
| `base` | Fast | Good (default) | ~1 GB |
| `small` | Moderate | Better | ~2 GB |
| `medium` | Slow | High | ~5 GB |
| `large` | Slowest | Best | ~10 GB |

For everyday use, `base` is recommended. Use `small` or `medium` if you need better accuracy for accented speech or technical terminology.
