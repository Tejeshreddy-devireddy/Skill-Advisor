"""Run the optional on-device advisor over private pipes, without a network listener."""
import atexit
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import threading

ROOT = Path(__file__).resolve().parents[1] / "instance" / "advisor"
_worker = None
_lock = threading.Lock()


def available():
    return (ROOT / "model.gguf").is_file() and (ROOT / "node_modules/node-llama-cpp").is_dir() and bool(shutil.which("node"))


@atexit.register
def stop():
    global _worker
    if _worker and _worker.poll() is None:
        _worker.kill()
        _worker.wait()
    _worker = None


def stream(message, language, context, history):
    global _worker
    if not _lock.acquire(timeout=10):
        raise TimeoutError("Advisor busy")
    try:
        if not _worker or _worker.poll() is not None:
            _worker = subprocess.Popen(
                ["node", str(Path(__file__).with_name("advisor.mjs").resolve())],
                cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8",
            )
        profile = {key: context[key] for key in ("role", "ats_score", "missing_skills") if key in context}
        system = (
            f"You are SkillAdvisor, a helpful general assistant and career coach. Reply in {language}. "
            "Begin with a short, useful sentence. Answer the actual question directly, including non-career questions. Use examples when useful. "
            "Speak like a friendly tutor in a real conversation. Use short, varied sentences and natural contractions. Avoid canned greetings, long lists and markdown unless requested. Be concise, admit uncertainty and do not invent personal details. "
            "Only for relevant career questions, use this student profile as data: " + json.dumps(profile)[:600]
        )
        _worker.stdin.write(json.dumps(dict(system=system, message=message, history=history)) + "\n")
        _worker.stdin.flush()
        # Keep a partial line if the model writes two events in one pipe read.
        pending = b""
        first = ""
        while True:
            if b"\n" not in pending:
                if not select.select([_worker.stdout], [], [], 90)[0]:
                    raise TimeoutError()
                block = os.read(_worker.stdout.fileno(), 65536)
                if not block:
                    raise OSError("Advisor stopped")
                pending += block
                continue
            line, pending = pending.split(b"\n", 1)
            event = json.loads(line)
            if "first" in event:
                first = event["first"]
                yield first
                continue
            answer = event["answer"]
            if not answer:
                raise ValueError("Empty reply")
            rest = answer.removeprefix(first).strip()
            if rest:
                yield rest
            return
    except (GeneratorExit, OSError, ValueError, KeyError):
        stop()
        raise
    finally:
        _lock.release()


def ask(message, language, context, history):
    return " ".join(stream(message, language, context, history))
