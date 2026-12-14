"""Fetch public inference weights into instance/ and verify them before use."""
import hashlib
from pathlib import Path
import subprocess

translator = "JustFrederik/nllb-200-distilled-600M-ct2-int8"
files = [
    ("unsloth/Qwen3-1.7B-GGUF", "Qwen3-1.7B-Q4_K_M.gguf", "advisor/model.gguf",
     "b139949c5bd74937ad8ed8c8cf3d9ffb1e99c866c823204dc42c0d91fa181897"),
    (translator, "model.bin", "nllb/model.bin", "ed1beaf75134de7505315a5223162f56acff397eff6b50638a500d3936fe707b"),
    (translator, "config.json", "nllb/config.json", "0c2f6fa2057c7264d052fb4a62ba3476eeae70487acddfa8e779a53a00cbf44c"),
    (translator, "shared_vocabulary.txt", "nllb/shared_vocabulary.txt", "a132a83330f45514c2476eb81d1d69b3c41762264d16ce0a7ea982e5d6c728e5"),
    (translator, "sentencepiece.bpe.model", "nllb/sentencepiece.bpe.model", "14bb8dfb35c0ffdea7bc01e56cea38b9e3d5efcdcb9c251d6b40538e1aab555a"),
]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


for repo, filename, relative, expected in files:
    dest = Path("instance") / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and digest(dest) == expected:
        continue
    partial = dest.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "4", "-o", str(partial),
                    f"https://huggingface.co/{repo}/resolve/main/{filename}"], check=True)
    if digest(partial) != expected:
        raise RuntimeError(f"Checksum mismatch for {filename}")
    partial.replace(dest)
