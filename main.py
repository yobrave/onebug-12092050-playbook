import hashlib
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SOURCE = ROOT / "entry.txt"
OUT = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
MAX_CHARS = 1000


def load_playbook():
    raw = SOURCE.read_bytes().decode("utf-8")
    text = raw.replace("\r\n", "\n").strip()
    if not text:
        raise SystemExit("playbook text is empty")
    return text


def audit(text):
    stats = {
        "chars": len(text),
        "words": len(text.split()),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "close_utc": "2026-12-10T00:30:00Z",
        "headroom": MAX_CHARS - len(text),
    }
    if not 1 <= stats["chars"] <= MAX_CHARS:
        raise SystemExit("gate wants 1..%d chars, got %d" % (MAX_CHARS, stats["chars"]))
    return stats


def emit(text):
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "entry.txt"
    target.write_text(text, encoding="utf-8", newline="\n")
    return target


def main():
    text = load_playbook()
    stats = audit(text)
    target = emit(text)
    reread = target.read_text(encoding="utf-8").strip()
    if reread != text:
        raise SystemExit("roundtrip mismatch")
    print(json.dumps({"verdict": "ok", "target": str(target), **stats}))


if __name__ == "__main__":
    main()
