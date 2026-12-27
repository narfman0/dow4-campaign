"""Where the recording of a line lies: named after who, mood, words and the reference clip, so a changed line or voice is spoken again."""
import hashlib
from pathlib import Path

V = Path(__file__).resolve().parent.parent / "voices"


def line_file(who, mood, text):
    ref = V / f"{who}_{mood}.wav"
    tag = hashlib.sha1(ref.read_bytes()).hexdigest() if ref.exists() else "-"
    return V / "lines" / (hashlib.sha1(f"{who}|{mood}|{tag}|{text}".encode()).hexdigest()[:16] + ".wav")
