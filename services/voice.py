"""On-device translation and opt-in Microsoft neural speech."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "instance"
SCRIPTS = {"hi": r"[ऀ-ॿ]", "te": r"[ఀ-౿]", "ta": r"[஀-௿]", "kn": r"[ಀ-೿]", "ml": r"[ഀ-ൿ]"}
VOICES = {
    "en": ("en-IN-NeerjaNeural", "en-IN-PrabhatNeural"),
    "te": ("te-IN-ShrutiNeural", "te-IN-MohanNeural"),
    "hi": ("hi-IN-SwaraNeural", "hi-IN-MadhurNeural"),
    "ta": ("ta-IN-PallaviNeural", "ta-IN-ValluvarNeural"),
    "ml": ("ml-IN-SobhanaNeural", "ml-IN-MidhunNeural"),
    "kn": ("kn-IN-SapnaNeural", "kn-IN-GaganNeural"),
}


def translate(text, source, target):
    if source == target or not any(c.isalpha() for c in text):
        return text
    request = json.dumps(dict(text=text, source=source, target=target))
    result = subprocess.run(
        [str(ROOT / "translate/bin/python"), str(Path(__file__).with_name("translate_text.py").resolve())],
        cwd=ROOT / "nllb", input=request, capture_output=True, check=True, timeout=60, encoding="utf8",
    ).stdout.strip()
    if not result or (target in SCRIPTS and not re.search(SCRIPTS[target], result)):
        raise ValueError("Untranslated reply")
    return result


def synthesize(text, voice, speed):
    # Use stdin to keep conversation text out of process listings.
    result = subprocess.run(
        [sys.executable, "-c", """
import asyncio, sys
sys.path.insert(0, 'voice')
import edge_tts
async def read():
    stream = edge_tts.Communicate(sys.stdin.read(), sys.argv[1], rate=sys.argv[2])
    async for chunk in stream.stream():
        if chunk['type'] == 'audio':
            sys.stdout.buffer.write(chunk['data'])
asyncio.run(read())
""", voice, f"{round(100 * (speed - 1)):+d}%"],
        cwd=ROOT, input=text.encode(), capture_output=True, check=True, timeout=45,
    )
    if not result.stdout:
        raise ValueError("No speech returned")
    return result.stdout
