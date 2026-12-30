"""Check the exported MP4s before copying the ten new edits to vd3."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FF = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        while block := source.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    items = []
    for name in ("scripts_a.json", "scripts_b.json"):
        items += json.loads((HERE / name).read_text(encoding="utf-8-sig"))["items"]
    reports = []
    for number, item in enumerate(items, 1):
        slug = item["slug"]
        mp4 = HERE / "renders" / f"{number:02}_{slug}.mp4"
        validation = HERE / "renders" / slug / "validation.json"
        if not mp4.exists() or not validation.exists():
            raise FileNotFoundError(f"Missing exported video or validation: {slug}")
        record = json.loads(validation.read_text(encoding="utf-8"))
        expected = (record["duration"] == 70 and record["width"] == 720 and record["height"] == 1280
                    and record["frames"] == 2100 and record["fps"] == "30/1" and record["video_codec"] == "h264"
                    and record["audio_codec"] == "aac" and record["voice"] == "pt-BR-AntonioNeural"
                    and record["shots"] == 13 and record["cuts"] == 12)
        if not expected:
            raise RuntimeError(f"Technical check failed for {slug}: {record}")
        if len(item["post"]) > 100 or item["post"].count("#") != 3:
            raise RuntimeError(f"Post caption failed for {slug}")
        ass = (HERE / "renders" / slug / "captions.ass").read_text(encoding="utf-8-sig")
        if ass.count("Dialogue: 3,") < 50:
            raise RuntimeError(f"Burned captions missing for {slug}")
        proc = subprocess.run([str(FF), "-hide_banner", "-i", str(mp4), "-af", "silencedetect=n=-55dB:d=0.30",
                               "-f", "null", "-"], capture_output=True, text=True, errors="replace")
        if proc.returncode:
            raise RuntimeError(f"Decode failed for {slug}: {proc.stderr[-700:]}")
        silences = len(re.findall(r"silence_start:", proc.stderr))
        if silences:
            raise RuntimeError(f"{slug}: {silences} silent stretches >=300ms")
        reports.append({"number": number, "slug": slug, "title": item["title"], "size_bytes": mp4.stat().st_size,
                        "sha256": digest(mp4), "duration_s": record["duration"], "width": record["width"],
                        "height": record["height"], "fps": 30, "shots": record["shots"], "cuts": record["cuts"],
                        "audio_silences_over_300ms": silences, "post_chars": len(item["post"]),
                        "post_hashtags": item["post"].count("#"), "mp4": mp4.relative_to(HERE).as_posix()})
        print(f"OK {number:02} {slug} {mp4.stat().st_size / 1_000_000:.1f}MB", flush=True)
    (HERE / "qa_batch.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ALL TEN EXPORTS PASSED", flush=True)


if __name__ == "__main__":
    main()
