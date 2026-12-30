"""Generate one continuous Antonio Neural narration per video script.

Usage (from this directory):
  "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" tts_batch.py scripts_a.json scripts_b.json

Dependencies are kept in ./_vendor. Output goes to ./voice/<slug>/, never to Desktop.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_vendor"))
import edge_tts  # type: ignore[import-not-found]  # noqa: E402


VOICE = "pt-BR-AntonioNeural"
FFMPEG = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")
FFPROBE = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffprobe.exe")
ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Palavra,Arial Black,72,&H0000EFFF,&H0000EFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,2,5,22,22,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def run(*args: object) -> str:
    process = subprocess.run([str(arg) for arg in args], text=True, capture_output=True)
    if process.returncode:
        raise RuntimeError(process.stderr[-1600:] or f"command failed: {args[0]}")
    return process.stdout


def duration(path: Path) -> float:
    return float(run(FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path).strip())


def stamp_srt(seconds: float) -> str:
    millis = round(max(0.0, seconds) * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def stamp_ass(seconds: float) -> str:
    centis = round(max(0.0, seconds) * 100)
    hours, centis = divmod(centis, 360_000)
    minutes, centis = divmod(centis, 6000)
    secs, centis = divmod(centis, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{centis:02}"


def normalize(value: str) -> str:
    return "".join(re.findall(r"[\wÀ-ÿ]+", value.casefold())).replace("_", "")


def load_items(paths: list[Path]) -> list[dict]:
    items: list[dict] = []
    slugs: set[str] = set()
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        for item in data["items"]:
            slug = item["slug"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
                raise ValueError(f"Unsafe slug: {slug!r}")
            if slug in slugs:
                raise ValueError(f"Duplicate slug: {slug}")
            lines = [line["speech"].strip() for line in item["lines"]]
            if not lines or any(not line for line in lines):
                raise ValueError(f"Empty narration line: {slug}")
            slugs.add(slug)
            items.append({"slug": slug, "title": item.get("title", slug), "lines": lines, "text": " ".join(lines)})
    return items


def write_timings(out: Path, events: list[dict], lines: list[str], tempo: float) -> tuple[int, bool]:
    scale = 1.0 / (10_000_000.0 * tempo)
    words = [event for event in events if event.get("type") == "WordBoundary" and event.get("text", "").strip()]
    if not words:
        # Current Edge responses can contain sentence boundaries only. Use those
        # exact spans and distribute their words within each spoken sentence.
        for sentence in events:
            if sentence.get("type") != "SentenceBoundary":
                continue
            tokens = re.findall(r"\S+", sentence.get("text", ""))
            if not tokens:
                continue
            weights = [max(1, len(re.findall(r"[\wÀ-ÿ]", token))) for token in tokens]
            total = sum(weights)
            offset = int(sentence["offset"])
            span = int(sentence["duration"])
            elapsed = 0
            for token, weight in zip(tokens, weights):
                start = offset + round(span * elapsed / total)
                elapsed += weight
                end = offset + round(span * elapsed / total)
                words.append({"type": "WordBoundary", "offset": start, "duration": end - start, "text": token})
    if not words:
        raise RuntimeError("Edge TTS did not provide speech boundaries")

    srt: list[str] = []
    ass: list[str] = [ASS_HEADER]
    word_times: list[dict] = []
    for index, event in enumerate(words, 1):
        start = max(0.0, int(event["offset"]) * scale)
        end = max(start + 0.04, (int(event["offset"]) + int(event["duration"])) * scale)
        word = str(event["text"]).strip().replace("{", "").replace("}", "").replace("\\N", " ")
        srt.append(f"{index}\n{stamp_srt(start)} --> {stamp_srt(end)}\n{word}\n\n")
        ass.append(f"Dialogue: 0,{stamp_ass(start)},{stamp_ass(end)},Palavra,,0,0,0,,{word}\n")
        word_times.append({"start": round(start, 3), "end": round(end, 3), "text": word})
    (out / "palavras_edge.srt").write_text("".join(srt), encoding="utf-8-sig")
    (out / "legendas.ass").write_text("".join(ass), encoding="utf-8-sig")
    (out / "palavras_tempos.json").write_text(json.dumps(word_times, ensure_ascii=False, indent=2), encoding="utf-8")

    # Match spoken words to the written scene lines so visual cuts can follow speech.
    scenes: list[dict] = []
    cursor = 0
    aligned = True
    for number, line in enumerate(lines, 1):
        target = normalize(line)
        collected = ""
        first = cursor
        while cursor < len(words) and len(collected) < len(target):
            collected += normalize(str(words[cursor]["text"]))
            cursor += 1
        if collected != target or first == cursor:
            aligned = False
            break
        start = int(words[first]["offset"]) * scale
        last = words[cursor - 1]
        end = (int(last["offset"]) + int(last["duration"])) * scale
        scenes.append({"scene": number, "start": round(start, 3), "end": round(end, 3), "speech": line})
    if cursor != len(words):
        aligned = False
    if aligned:
        (out / "frases_tempos.json").write_text(json.dumps(scenes, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(words), aligned


async def synthesize(item: dict, target: float, rate: str, pitch: str, force: bool) -> dict:
    slug = item["slug"]
    out = HERE / "voice" / slug
    out.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(item["text"].encode("utf-8")).hexdigest()
    report_file = out / "tts_report.json"
    if report_file.exists() and not force:
        previous = json.loads(report_file.read_text(encoding="utf-8"))
        if previous.get("source_sha256") == digest and (out / "voz_mix.wav").exists():
            return {"slug": slug, "status": "cached", **previous}
        raise RuntimeError(f"{slug}: narration changed; pass --force to regenerate")

    # Keep requests short enough for the Edge service; concatenate without inserted silence.
    media_tmp = out / "voz_antonio.tmp.mp3"
    meta_tmp = out / "edge_metadata.tmp.jsonl"
    for stale in (media_tmp, meta_tmp):
        stale.unlink(missing_ok=True)
    chunks = [item["lines"][start:start + 8] for start in range(0, len(item["lines"]), 8)]
    chunk_media: list[Path] = []
    events: list[dict] = []
    elapsed_ticks = 0
    for number, lines in enumerate(chunks, 1):
        part = out / f"antonio_part_{number:02}.mp3"
        meta = out / f"antonio_part_{number:02}.jsonl"
        if force:
            part.unlink(missing_ok=True)
            meta.unlink(missing_ok=True)
        if not (part.exists() and part.stat().st_size > 0 and meta.exists()):
            last_error: Exception | None = None
            for attempt in range(5):
                try:
                    await asyncio.wait_for(
                        edge_tts.Communicate(" ".join(lines), VOICE, rate=rate, pitch=pitch).save(str(part), str(meta)),
                        timeout=90,
                    )
                    if part.stat().st_size == 0:
                        raise RuntimeError("Edge TTS returned no audio")
                    break
                except Exception as exc:
                    last_error = exc
                    part.unlink(missing_ok=True)
                    meta.unlink(missing_ok=True)
                    if attempt < 4:
                        await asyncio.sleep(4 * (attempt + 1))
            else:
                raise RuntimeError(f"{slug} part {number}: Edge TTS failed: {last_error}")
        for line in meta.read_text(encoding="utf-8").splitlines():
            if line.strip():
                event = json.loads(line)
                event["offset"] += elapsed_ticks
                events.append(event)
        elapsed_ticks += round(duration(part) * 10_000_000)
        chunk_media.append(part)
    listing = out / "antonio_parts.txt"
    listing.write_text("".join(f"file '{part.as_posix()}'\n" for part in chunk_media), encoding="utf-8")
    run(FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing,
        "-c", "copy", media_tmp)
    meta_tmp.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events), encoding="utf-8")

    media = out / "voz_antonio.mp3"
    metadata = out / "edge_metadata.jsonl"
    media_tmp.replace(media)
    meta_tmp.replace(metadata)
    raw_seconds = duration(media)
    tempo = raw_seconds / target
    if not 0.8 <= tempo <= 1.25:
        raise RuntimeError(f"{slug}: voice lasts {raw_seconds:.1f}s; revise script length before time-stretching")
    word_count, aligned = write_timings(out, events, item["lines"], tempo)
    (out / "narracao.txt").write_text(item["text"], encoding="utf-8")
    audio_filter = (
        f"rubberband=tempo={tempo:.7f}:pitch=1,"
        "bass=g=2:f=130,acompressor=threshold=-19dB:ratio=2:attack=8:release=90,"
        "alimiter=limit=0.95,apad,atrim=0:70"
    )
    run(FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", media,
        "-af", audio_filter, "-ar", "44100", "-ac", "1", out / "voz_mix.wav")
    report = {
        "voice": VOICE,
        "rate": rate,
        "pitch": pitch,
        "source_sha256": digest,
        "script_words": len(re.findall(r"[\wÀ-ÿ]+", item["text"])),
        "edge_words": word_count,
        "raw_voice_s": round(raw_seconds, 3),
        "target_voice_s": target,
        "tempo": round(tempo, 5),
        "output_s": round(duration(out / "voz_mix.wav"), 3),
        "scene_timings_aligned": aligned,
    }
    report_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"slug": slug, "status": "ok", **report}


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", nargs="*", type=Path, help="JSON files with {items:[{slug, lines:[{speech}]}]}")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--only", action="append", help="Generate only this slug (repeatable)")
    parser.add_argument("--rate", default="+4%")
    parser.add_argument("--pitch", default="-2Hz")
    parser.add_argument("--target-voice-sec", type=float, default=68.5)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not callable(getattr(edge_tts, "Communicate", None)):
        raise RuntimeError("edge-tts is not readable in ./_vendor; run with access to that package")
    paths = args.scripts or [HERE / "scripts_a.json", HERE / "scripts_b.json"]
    items = load_items(paths)
    if args.only:
        wanted = set(args.only)
        items = [item for item in items if item["slug"] in wanted]
        missing = wanted - {item["slug"] for item in items}
        if missing:
            raise ValueError(f"Unknown slugs: {', '.join(sorted(missing))}")
    semaphore = asyncio.Semaphore(max(1, args.jobs))

    async def worker(item: dict) -> dict:
        async with semaphore:
            print(f"START {item['slug']}", flush=True)
            try:
                result = await synthesize(item, args.target_voice_sec, args.rate, args.pitch, args.force)
                print(f"DONE {item['slug']} {result['status']} {result['raw_voice_s']}s", flush=True)
                return result
            except Exception as exc:
                print(f"FAIL {item['slug']}: {exc}", flush=True)
                return {"slug": item["slug"], "status": "error", "message": str(exc)}

    results = await asyncio.gather(*(worker(item) for item in items))
    (HERE / "voice_batch_report.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    if any(result["status"] == "error" for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
