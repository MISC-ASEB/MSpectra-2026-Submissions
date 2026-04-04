from __future__ import annotations

import platform


def main() -> None:
    if platform.system() != "Windows":
        print("Windows SAPI voices are only available on Windows.")
        return

    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        voices = speaker.GetVoices()
        for index in range(voices.Count):
            voice = voices.Item(index)
            print(f"{index}: {voice.GetDescription()}")
    finally:
        pythoncom.CoUninitialize()


if __name__ == "__main__":
    main()
