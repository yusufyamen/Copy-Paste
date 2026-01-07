import argparse
import re
import sys
import time
from pathlib import Path

try:
    import pyautogui
except ImportError as exc:
    sys.stderr.write("pyautogui is required. Install with: pip install pyautogui\n")
    raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Type text from a file into the active window at a target WPM."
    )
    parser.add_argument(
        "file",
        help="Path to the text file to type."
    )
    parser.add_argument(
        "wpm",
        type=float,
        help="Target words per minute (must be > 0)."
    )
    parser.add_argument(
        "--start-delay",
        type=float,
        default=3.0,
        help="Seconds to wait before typing begins (default: 3)."
    )
    parser.add_argument(
        "--fail-safe",
        action="store_true",
        help="Enable pyautogui fail-safe (move mouse to top-left to abort)."
    )
    return parser.parse_args()


def read_tokens(path: str) -> list[str]:
    text = Path(path).read_text(encoding="utf-8")
    return re.findall(r"\S+|\s+", text)


def main() -> None:
    args = parse_args()
    if args.wpm <= 0:
        sys.stderr.write("wpm must be > 0\n")
        sys.exit(1)

    chars_per_minute = args.wpm * 5.0
    seconds_per_char = 60.0 / chars_per_minute
    tokens = read_tokens(args.file)

    pyautogui.FAILSAFE = bool(args.fail_safe)
    pyautogui.PAUSE = 0

    print(
        f"Loaded {len(tokens)} tokens. Typing starts in {args.start_delay} seconds... "
        f"Target {args.wpm:.2f} WPM (~{chars_per_minute:.1f} CPM)."
    )
    time.sleep(args.start_delay)

    for token in tokens:
        for ch in token:
            if ch.isalpha() and ch.isupper():
                pyautogui.keyDown("shift")
                pyautogui.press(ch.lower())
                pyautogui.keyUp("shift")
            else:
                pyautogui.typewrite(ch)
            time.sleep(seconds_per_char)

    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.stderr.write("Interrupted.\n")
