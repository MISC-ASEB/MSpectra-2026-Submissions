from __future__ import annotations

from voice_agent.app import VoiceAgentApplication


def main() -> None:
    app = VoiceAgentApplication()
    response = app.start_session(synthesize=False)
    print(f"agent> {response.text}")

    while True:
        user_text = input("you> ").strip()
        if not user_text:
            continue
        if user_text.lower() in {"exit", "quit"}:
            break
        response = app.handle_text(response.session_id, user_text, synthesize=False)
        print(f"agent> {response.text}")
        if response.end_call:
            break


if __name__ == "__main__":
    main()
