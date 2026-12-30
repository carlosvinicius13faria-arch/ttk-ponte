"""Render the ten new vertical science edits from Antonio narration and 3D storyboards.

The source folder is the TTK Ponte checkout. Final MP4s remain in renders/ until
they have passed probe validation and can be copied to the user's vd3 folder.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FF = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")
PROBE = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffprobe.exe")
BED = HERE.parent / "videotik_retomada" / "video_novo_09_raios" / "trilha_impactos.wav"
FPS = 30
DURATION = 70
WIDTH = 720
HEIGHT = 1280

# Each code is an actual story beat: H is the separate opening image, A-D are
# the four panels in storyboard.png, E-H the pressure-cooker comparison.
SHOTS = {
    "pimenta_capsaicina": "H B A C C B B D D C H D".split(),
    "gelo_flutua": "H A A B B A C C C C D D".split(),
    "polvo_tres_coracoes": "H A B B A C A B C D D D".split(),
    "banana_radioativa": "H A B B C C A B C D D D".split(),
    "dioneia": "H A A B B C C C C D D D".split(),
    "agua_ferve_altitude": "A B B A B C C E F G I D".split(),
    "camaleao_muda_cor": "A A C C A B B B C C D D".split(),
    "cavalo_marinho_macho": "A A B B B A A C C C D D".split(),
    "formiga_fungo": "A A B B B C C D A B C D".split(),
    "morcego_ecolocalizacao": "A A B B B C C C D D D A".split(),
}


def run(args: list[str | Path], cwd: Path | None = None) -> str:
    cmd = [str(x) for x in args]
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, errors="replace")
    if proc.returncode:
        raise RuntimeError(f"{' '.join(cmd[:5])}: {proc.stderr[-2500:]}")
    return proc.stdout


def stamp(seconds: float) -> str:
    cs = round(max(0, seconds) * 100)
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def escape(text: str) -> str:
    return text.replace("\\", " ").replace("{", "").replace("}", "").replace("\n", "\\N")


def load_items() -> list[dict]:
    items: list[dict] = []
    for name in ("scripts_a.json", "scripts_b.json"):
        items += json.loads((HERE / name).read_text(encoding="utf-8-sig"))["items"]
    if len(items) != 10 or len({x["slug"] for x in items}) != 10:
        raise ValueError("Expected ten unique scripts")
    return items


def bounds(phrases: list[dict]) -> list[int]:
    if len(phrases) != 23:
        raise ValueError("Expected exactly 23 narration lines")
    indexes = [0] + list(range(1, 22, 2))
    result = [0] + [round(float(phrases[i]["start"]) * FPS) for i in indexes[1:]] + [DURATION * FPS]
    if len(result) != 13 or any(b <= a for a, b in zip(result, result[1:])):
        raise ValueError(f"Invalid scene bounds: {result}")
    return result


def visual(slug: str, code: str) -> tuple[Path, str]:
    base = HERE / "assets" / slug
    if slug == "cavalo_marinho_macho" and code == "B":
        # The generated multi-panel transfer depiction had incorrect anatomy.
        return base / "courtship.png", ""
    if slug == "banana_radioativa" and code == "B":
        # Show ordinary fruit tissue, not an invented mineral crystal deposit.
        return base / "slice.png", ""
    if code == "H":
        return base / "01.png", ""
    if code in "ABCD":
        sheet = base / "storyboard.png"
        quadrant = "ABCD".index(code)
    else:
        sheet = base / "pressure_storyboard.png"
        quadrant = "EFGI".index(code)
    x = "2" if quadrant % 2 == 0 else "iw/2+2"
    y = "2" if quadrant < 2 else "ih/2+2"
    return sheet, f"crop=iw/2-4:ih/2-4:{x}:{y},"


def make_captions(item: dict, phrases: list[dict], words: list[dict], frame_bounds: list[int], out: Path) -> None:
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Palavra,Arial Black,59,&H00FFFFFF,&H00FFFFFF,&H00101B22,&H80000000,-1,0,0,0,100,100,0,0,1,5,1,2,44,44,194,1
Style: Topico,Arial Black,39,&H0000DFFF,&H0000DFFF,&H00101B22,&H90000000,-1,0,0,0,100,100,0,0,1,4,1,8,38,38,138,1
Style: Marca,Arial,24,&H00E6E6E6,&H00E6E6E6,&H00101B22,&H90000000,-1,0,0,0,100,100,1,0,1,2,0,7,38,38,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = [header, f"Dialogue: 2,{stamp(0)},{stamp(DURATION)},Marca,,0,0,0,,E SE? ABSURDO\\N{escape(item['title'].upper())}\n"]
    starts = [0] + list(range(1, 22, 2))
    for shot, (start, end) in enumerate(zip(frame_bounds, frame_bounds[1:])):
        label = item["lines"][starts[shot]]["label"].upper()
        if len(label) > 23:
            label = label[:23].rsplit(" ", 1)[0]
        label_start = start / FPS + 0.13
        label_end = min(end / FPS - 0.1, label_start + 2.7)
        rows.append(f"Dialogue: 1,{stamp(label_start)},{stamp(label_end)},Topico,,0,0,0,,{{\\fad(100,240)}}{escape(label)}\n")
    # Two words per caption keeps the slang punchy without a 150-flash sequence.
    for index in range(0, len(words), 2):
        group = words[index:index + 2]
        phrase = " ".join(x["text"] for x in group).strip()
        begin = float(group[0]["start"])
        finish = min(DURATION - 0.2, float(group[-1]["end"]) + 0.04)
        if finish <= begin:
            continue
        size = 48 if len(phrase) > 17 else 59
        slang = bool(re.search(r"\b(caralho|porra|merda)\b", phrase, flags=re.I))
        color = r"\c&H0000DFFF&" if slang else ""
        rows.append(f"Dialogue: 3,{stamp(begin)},{stamp(finish)},Palavra,,0,0,0,,{{\\fs{size}{color}\\fad(40,70)}}{escape(phrase.upper())}\n")
    out.write_text("".join(rows), encoding="utf-8-sig")


def render_clip(slug: str, number: int, code: str, frames: int, out: Path) -> None:
    source, crop = visual(slug, code)
    if not source.exists():
        raise FileNotFoundError(source)
    if out.exists():
        info = json.loads(run([PROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "json", out]))
        if int(info["streams"][0].get("nb_frames", 0)) == frames and source.stat().st_mtime <= out.stat().st_mtime:
            return
    if number == 100:  # punch-in during the opening hook
        zoom = "1.14+0.00035*on"
    elif number == 101:  # clean wider cut before the explanation
        zoom = "1.015+0.00022*on"
    else:
        zoom = "1.018+0.00022*on" if number % 2 else "1.075-0.00022*on"
    x = "(iw-iw/zoom)/2+8*sin(on/31)"
    y = "(ih-ih/zoom)/2+5*sin(on/37)"
    vf = (
        crop +
        "scale=900:1600:force_original_aspect_ratio=increase:flags=lanczos,"
        "crop=900:1600,"
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d=1:s={WIDTH}x{HEIGHT}:fps={FPS},"
        "format=yuv420p"
    )
    run([FF, "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", str(FPS),
         "-i", source, "-vf", vf, "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "ultrafast",
         "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), out])


def render(item: dict, index: int) -> dict:
    slug = item["slug"]
    voice = HERE / "voice" / slug
    phrases = json.loads((voice / "frases_tempos.json").read_text(encoding="utf-8"))
    words = json.loads((voice / "palavras_tempos.json").read_text(encoding="utf-8"))
    frame_bounds = bounds(phrases)
    out_dir = HERE / "renders" / slug
    clips_dir = out_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    caption = out_dir / "captions.ass"
    make_captions(item, phrases, words, frame_bounds, caption)
    order = SHOTS[slug]
    for number, (code, left, right) in enumerate(zip(order, frame_bounds, frame_bounds[1:]), 1):
        render_clip(slug, number, code, right - left, clips_dir / f"shot_{number:02}.mp4")
        print(f"{index:02} {slug}: shot {number:02}/12", flush=True)
    # A second camera cut in the opening creates a punchy first 1.5 seconds.
    hook_frames = min(42, (frame_bounds[1] - frame_bounds[0]) // 2)
    render_clip(slug, 100, order[0], hook_frames, clips_dir / "hook.mp4")
    render_clip(slug, 101, order[0], frame_bounds[1] - hook_frames, clips_dir / "shot_01_short.mp4")
    listing = out_dir / "clips.txt"
    clip_order = [clips_dir / "hook.mp4", clips_dir / "shot_01_short.mp4"] + [clips_dir / f"shot_{n:02}.mp4" for n in range(2, 13)]
    listing.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clip_order), encoding="utf-8")
    base = out_dir / "base.mp4"
    run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing,
         "-c", "copy", base])
    final = HERE / "renders" / f"{index:02}_{slug}.mp4"
    audio = "[1:a]volume=1.0[v];[2:a]volume=0.13[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
    run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-i", voice / "voz_mix.wav",
         "-stream_loop", "-1", "-i", BED, "-filter_complex", audio, "-vf", "ass=captions.ass",
         "-map", "0:v", "-map", "[a]", "-t", str(DURATION), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", final], cwd=out_dir)
    info = json.loads(run([PROBE, "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames",
                           "-of", "json", final]))
    video = next(x for x in info["streams"] if x["codec_type"] == "video")
    sound = next(x for x in info["streams"] if x["codec_type"] == "audio")
    report = {
        "slug": slug, "file": str(final), "duration": float(info["format"]["duration"]),
        "size": int(info["format"]["size"]), "width": video["width"], "height": video["height"],
        "frames": int(video["nb_frames"]), "fps": video["r_frame_rate"], "video_codec": video["codec_name"],
        "audio_codec": sound["codec_name"], "voice": "pt-BR-AntonioNeural", "shots": len(clip_order),
        "cuts": len(clip_order) - 1, "visual_order": [order[0]] + order, "sources": item.get("sources", []),
    }
    (out_dir / "validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not (69.8 <= report["duration"] <= 70.1 and report["width"] == WIDTH and report["height"] == HEIGHT
            and report["frames"] == DURATION * FPS and report["video_codec"] == "h264" and report["audio_codec"] == "aac"):
        raise RuntimeError(f"Video validation failed: {report}")
    print(f"DONE {index:02} {slug} {report['size'] / 1_000_000:.1f}MB", flush=True)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", action="append", help="Render only this script slug")
    args = parser.parse_args()
    items = load_items()
    if args.only and set(args.only) - {x["slug"] for x in items}:
        raise ValueError("Unknown slug in --only")
    for index, item in enumerate(items, 1):
        if not args.only or item["slug"] in args.only:
            render(item, index)


if __name__ == "__main__":
    main()
