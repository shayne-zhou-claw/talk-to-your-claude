"""Main entry point for Talk to Your Claude."""
import argparse

from src.claude_session import SessionManager
from src.conversation import ConversationManager
from src.session_mode import SessionModeManager
from src.stt import SpeechToText
from src.tts import TextToSpeech


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Talk to Your Claude - Real-time voice dialogue"
    )
    parser.add_argument(
        "--mode", "-m",
        default="business",
        choices=["business", "debate", "emotional_support", "learning", "brainstorm", "problem_solving"],
        help="Conversation mode"
    )
    parser.add_argument(
        "--whisper-model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size"
    )
    parser.add_argument(
        "--listen-duration",
        type=float,
        default=5.0,
        help="Max listening duration in seconds"
    )
    parser.add_argument(
        "--tts-rate",
        type=int,
        default=200,
        help="TTS speech rate"
    )
    parser.add_argument(
        "--test-mode",
        action="store_true",
        help="Run in test mode with mock responses"
    )
    return parser.parse_args()


def detect_mode_from_speech(stt: SpeechToText, mode_manager: SessionModeManager) -> str | None:
    """Try to detect conversation mode from user speech.
    
    Args:
        stt: Speech-to-text instance
        mode_manager: Session mode manager
        
    Returns:
        Detected mode or None
    """
    print("请说明对话模式 (business, debate, emotional_support, learning, brainstorm, problem_solving)")
    print("或者直接开始对话...")

    try:
        speech = stt.listen(duration=3.0)
        if speech:
            mode = mode_manager.parse_mode_from_speech(speech)
            if mode:
                print(f"检测到模式: {mode}")
                return mode
    except Exception as e:
        print(f"模式检测跳过: {e}")

    return None


def main():
    """Main loop for voice conversation."""
    args = parse_args()

    print("🎤 Initializing Talk to Your Claude...")
    print(f"Mode: {args.mode}")
    print(f"Whisper model: {args.whisper_model}")
    print()

    stt = SpeechToText(model_name=args.whisper_model)
    tts = TextToSpeech(rate=args.tts_rate)
    mode_manager = SessionModeManager(default_mode=args.mode)
    session_manager = SessionManager()
    conversation_manager = ConversationManager()

    detected_mode = detect_mode_from_speech(stt, mode_manager)
    if detected_mode:
        mode_manager.set_mode(detected_mode)

    current_mode = mode_manager.get_current_mode()
    print(f"\n当前模式: {current_mode.emoji} {current_mode.mode_name}")
    print(f"系统提示: {current_mode.system_prompt[:50]}...")

    if not args.test_mode:
        session = session_manager.create_session(
            mode=current_mode.mode_name,
            system_prompt=current_mode.system_prompt
        )
        print(f"✓ Claude Session 创建成功: {session.session_id[:8]}...")
    else:
        print("⚠️ Test mode - no actual Claude session")

    print("\n" + "="*50)
    print("开始对话！说 '退出' 或 'quit' 结束对话")
    print("="*50 + "\n")

    try:
        while True:
            print("\n🎤 正在 listening...")

            try:
                user_input = stt.listen(duration=args.listen_duration)
            except Exception as e:
                print(f"⚠️ 录音错误: {e}")
                continue

            if not user_input:
                print("未检测到语音，继续监听...")
                continue

            print(f"👤 你说: {user_input}")

            if user_input.lower() in ["quit", "退出", "exit", "stop"]:
                print("👋 正在结束对话...")
                break

            if user_input.lower() in ["总结", "summary"]:
                print("\n" + conversation_manager.get_summary_text())
                continue

            conversation_manager.add_message("user", user_input)

            if args.test_mode:
                response = f"[Test mode] Received: {user_input}"
            else:
                try:
                    response = session_manager.active_session.send_message(user_input)
                except Exception as e:
                    print(f"❌ Claude API 错误: {e}")
                    continue

            conversation_manager.add_message("assistant", response)

            print(f"🤖 Claude: {response}")

            print("\n🔊 正在朗读回复...")
            tts.speak(response)

    except KeyboardInterrupt:
        print("\n\n👋 对话被中断")

    finally:
        print("\n" + "="*50)
        print("📝 对话总结:")
        print("="*50)
        print(conversation_manager.get_summary_text())

        tts.stop()


if __name__ == "__main__":
    main()
