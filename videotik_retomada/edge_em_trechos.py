"""Gera uma narração Edge TTS Antônio em três pedidos curtos."""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_vendor"))
import edge_tts
import produzir

PROBE = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffprobe.exe")
FF = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")


def duration(path):
    return float(subprocess.check_output([str(PROBE), "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], text=True))


async def main(name):
    out = HERE / name
    lines = [row[0] for row in produzir.VIDEOS[name]["lines"]]
    chunks = [lines[:8], lines[8:16], lines[16:]]
    audios = []
    events = []
    elapsed = 0
    for index, group in enumerate(chunks, 1):
        audio = out / f"antonio_trecho_{index}.mp3"
        meta = out / f"antonio_trecho_{index}.jsonl"
        if not audio.exists() or audio.stat().st_size == 0:
            for attempt in range(5):
                try:
                    await edge_tts.Communicate(" ".join(group), "pt-BR-AntonioNeural", rate="+4%", pitch="-2Hz").save(str(audio), str(meta))
                    break
                except Exception:
                    if attempt == 4:
                        raise
                    await asyncio.sleep(8 * (attempt + 1))
        audios.append(audio)
        for line in meta.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            event["offset"] += elapsed
            events.append(event)
        elapsed += round(duration(audio) * 10000000)
        print("trecho", index, "pronto", flush=True)
        if index < len(chunks):
            await asyncio.sleep(12)
    listing = out / "antonio_trechos.txt"
    listing.write_text("".join(f"file '{audio.as_posix()}'\n" for audio in audios), encoding="utf-8")
    subprocess.run([str(FF), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(out / "voz_antonio.mp3")], check=True)
    (out / "voz_antonio_metadata.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in events), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
