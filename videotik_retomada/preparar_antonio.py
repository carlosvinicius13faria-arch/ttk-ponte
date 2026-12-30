"""Prepara a voz Antônio Neural e as legendas de uma história nova."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import produzir

HERE = Path(__file__).resolve().parent
FF = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")
PROBE = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffprobe.exe")


def stamp(seconds: float) -> str:
    centis = round(seconds * 100)
    hours, centis = divmod(centis, 360000)
    minutes, centis = divmod(centis, 6000)
    secs, centis = divmod(centis, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{centis:02}"


def srt_stamp(seconds: float) -> str:
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3600000)
    minutes, millis = divmod(millis, 60000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def main(name: str):
    out = HERE / name
    config = produzir.VIDEOS[name]
    audio = out / "voz_antonio.mp3"
    metadata = out / "voz_antonio_metadata.jsonl"
    if not audio.exists() or not metadata.exists():
        raise FileNotFoundError("Gere voz_antonio.mp3 e voz_antonio_metadata.jsonl com Edge TTS primeiro.")
    events = [json.loads(line) for line in metadata.read_text(encoding="utf-8").splitlines()]
    events = [event for event in events if event["type"] == "SentenceBoundary"]
    def normalized(value: str) -> str:
        return "".join(re.findall(r"[\wÀ-ÿ]+", value.lower()))

    merged = []
    pending = []
    for line in config["lines"]:
        target = normalized(line[0])
        while normalized(" ".join(item["text"] for item in pending)) != target:
            if not events:
                raise RuntimeError(f"Faltam eventos para {line[0]}")
            pending.append(events.pop(0))
            if not target.startswith(normalized(" ".join(item["text"] for item in pending))):
                raise RuntimeError(f"Texto do Edge TTS divergiu: {line[0]}")
        first = dict(pending[0])
        last = pending[-1]
        first["duration"] = last["offset"] + last["duration"] - first["offset"]
        merged.append(first)
        pending.clear()
    events = merged
    if len(events) != len(config["lines"]):
        raise RuntimeError(f"{len(events)} frases no TTS, {len(config['lines'])} no roteiro")
    original_duration = float(subprocess.check_output([str(PROBE), "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio)], text=True))
    tempo = original_duration / 67.0
    subprocess.run([str(FF), "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio),
                    "-af", f"rubberband=tempo={tempo:.6f}:pitch=1,bass=g=2:f=130,acompressor=threshold=-19dB:ratio=2:attack=8:release=90,alimiter=limit=0.95",
                    "-ar", "44100", "-ac", "1", str(out / "voz.wav")], check=True)
    scale = 1.0 / tempo / 10000000.0
    header = """[Script Info]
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
    ass = [header]
    srt = []
    timings = []
    index = 0
    for line, event in zip(config["lines"], events):
        start = event["offset"] * scale
        end = (event["offset"] + event["duration"]) * scale
        words = re.findall(r"[\wÀ-ÿ]+[?!.,;:]?", line[0])
        weights = [max(1, len(re.findall(r"[aeiouáéíóúâêôãõ]+", word.lower()))) for word in words]
        total = sum(weights)
        elapsed = 0
        for word, weight in zip(words, weights):
            word_start = start + (end - start) * elapsed / total
            elapsed += weight
            word_end = start + (end - start) * elapsed / total
            ass.append(f"Dialogue: 0,{stamp(word_start)},{stamp(word_end)},Palavra,,0,0,0,,{word}\n")
            index += 1
            srt.append(f"{index}\n{srt_stamp(word_start)} --> {srt_stamp(word_end)}\n{word}\n\n")
        timings.append({"start": round(start, 3), "end": round(end, 3), "text": line[0]})
    (out / "legendas.ass").write_text("".join(ass), encoding="utf-8-sig")
    (out / "palavras.srt").write_text("".join(srt), encoding="utf-8-sig")
    (out / "frases_tempos.json").write_text(json.dumps(timings, ensure_ascii=False, indent=2), encoding="utf-8")
    produzir.m.make_music(out)
    print(json.dumps({"voice_seconds": original_duration, "tempo": tempo, "phrases": len(timings), "caption_words": index}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
