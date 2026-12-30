"""Montagem cinematográfica: imagens originais, câmera leve, narração e legendas."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPELINE = HERE / "produzir.py"
spec = importlib.util.spec_from_file_location("videotik_produzir", PIPELINE)
p = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(p)
FF = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffmpeg.exe")
PROBE = Path(r"C:\Users\Bruno\Desktop\videotik\_tools\bin\ffprobe.exe")


def run(args: list[str | Path], *, cwd: Path | None = None, check: bool = True):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True, errors="replace")
    if check and result.returncode:
        raise RuntimeError(result.stderr[-2500:])
    return result


def phrase_gaps(out: Path) -> list[tuple[float, float]]:
    precise = out / "frases_tempos.json"
    if precise.exists():
        phrases = json.loads(precise.read_text(encoding="utf-8"))
        if len(phrases) != 23:
            raise RuntimeError(f"Esperadas 23 frases cronometradas em {out.name}")
        return [(phrases[i]["end"], phrases[i + 1]["start"]) for i in range(22)]
    speech = out / "voz.wav"
    length = float(run([PROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", speech]).stdout)
    detected = run([FF, "-hide_banner", "-i", speech, "-af", "silencedetect=n=-36dB:d=0.09", "-f", "null", "-"], check=False)
    pauses = [
        (float(end) - float(duration), float(end), float(duration))
        for end, duration in re.findall(r"silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)", detected.stderr)
    ]
    if "cebola" in out.name:
        gaps = [(s, e) for s, e, d in pauses if d >= 0.25 and e < length - 0.15]
    elif "jupiter" in out.name:
        gaps = [(s, e) for s, e, d in pauses if d >= 0.30 and e < length - 0.15 and not 46.0 < s < 46.3]
    else:
        raise RuntimeError(f"Mapeamento de pausas ainda não definido para {out.name}")
    if len(gaps) != 22:
        raise RuntimeError(f"Esperadas 22 pausas de frases, mas houve {len(gaps)} em {out.name}")
    return gaps


def make_ass(out: Path, title: str):
    original = (out / "legendas.ass").read_text(encoding="utf-8-sig")
    original = re.sub(
        r"^Style: Palavra,.*$",
        "Style: Palavra,Arial Black,65,&H0000EFFF,&H0000EFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,2,2,22,22,135,1",
        original,
        flags=re.M,
    )
    original = original.replace(
        "[Events]\n",
        "Style: Gancho,Arial Black,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,8,28,28,110,1\n\n[Events]\n",
    )
    original += f"Dialogue: 1,0:00:00.00,0:00:01.80,Gancho,,0,0,0,,{title}\n"
    (out / "legendas_3d.ass").write_text(original, encoding="utf-8-sig")


def render(name: str):
    out = HERE / name
    images = out / "cenas_3d"
    if "insetos" in name:
        order = [1, 3, 5, 6, 7, 2, 8, 9, 10, 11, 4, 12]
    elif "atrito" in name:
        order = [1, 2, 3, 4, 4, 5, 6, 3, 7, 8, 8, 1]
    elif "plastico" in name:
        order = [1, 2, 2, 3, 4, 4, 5, 5, 1, 6, 6, 6]
    elif "aneis" in name:
        order = [1, 2, 2, 3, 4, 5, 5, 6, 6, 2, 1, 1]
    elif "branquias" in name:
        order = [1, 2, 2, 3, 4, 4, 5, 5, 5, 3, 6, 6]
    elif "ultravioleta" in name:
        order = [1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6]
    elif "raios" in name:
        order = [1, 2, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6]
    else:
        order = list(range(1, 13))
    paths = [images / f"{n:02}.png" for n in order]
    missing = [x for x in paths if not x.exists()]
    if missing:
        raise RuntimeError(f"Faltam imagens em {name}: {missing}")
    gaps = phrase_gaps(out)
    boundaries = [0] + [round(((gaps[i][0] + gaps[i][1]) / 2) * 30) for i in range(1, 22, 2)] + [2070]
    counts = [b - a for a, b in zip(boundaries, boundaries[1:])]
    if len(counts) != 12 or sum(counts) != 2070 or min(counts) < 60:
        raise RuntimeError(f"Duração de cenas inválida: {counts}")
    if "cebola" in name:
        title = "CARALHO, SABIA DESSA?"
    elif "insetos" in name:
        title = "SUMIRAM TODOS OS INSETOS?!"
    elif "atrito" in name:
        title = "SUMIU O ATRITO?!"
    elif "plastico" in name:
        title = "SUMIU TODO O PLÁSTICO?!"
    elif "aneis" in name:
        title = "TERRA GANHOU ANÉIS?!"
    elif "branquias" in name:
        title = "RESPIRAR NA ÁGUA?!"
    elif "ultravioleta" in name:
        title = "VISÃO ULTRAVIOLETA?!"
    elif "raios" in name:
        title = "E SE OS RAIOS SUMISSEM?!"
    else:
        title = "CADÊ O CHÃO?"
    make_ass(out, title)
    version = "_v2" if "insetos" in name else ""
    clips = out / f"clipes_3d{version}"
    clips.mkdir(exist_ok=True)
    for i, (image, frames) in enumerate(zip(paths, counts), 1):
        clip = clips / f"cena_{i:02}.mp4"
        if clip.exists():
            frame_count = run([PROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "default=nw=1:nk=1", clip]).stdout.strip()
            if frame_count == str(frames):
                continue
        direction = 1 if i % 2 else -1
        zoom = "1.025+0.00028*on" if direction == 1 else "1.090-0.00028*on"
        panx = 11 * direction
        pany = 8 * (-direction)
        vf = (
            "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
            "crop=1080:1920,"
            f"zoompan=z='{zoom}':x='(iw-iw/zoom)/2+{panx}*sin(on/38)':"
            f"y='(ih-ih/zoom)/2+{pany}*sin(on/47)':d=1:s=1080x1920:fps=30,"
            "format=yuv420p"
        )
        run([FF, "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "30", "-i", image,
             "-vf", vf, "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-r", "30", clip])
        print(name, "cena", i, "/ 12", flush=True)
    listfile = out / f"clipes_3d{version}.txt"
    listfile.write_text("".join(f"file '{(clips / f'cena_{i:02}.mp4').as_posix()}'\n" for i in range(1, 13)), encoding="utf-8")
    base = out / f"video_base_3d{version}.mp4"
    run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
         "-c", "copy", base])
    final = out / f"{name}_3d{version}.mp4"
    voice_pitch = "1" if (out / "frases_tempos.json").exists() else "0.93"
    audio = (
        f"[1:a]rubberband=pitch={voice_pitch}:tempo=1,bass=g=3:f=130,acompressor=threshold=-19dB:ratio=2:attack=8:release=90,"
        "volume=1.22,apad,atrim=0:69[v];[2:a]volume=0.30[m];"
        "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
    )
    run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-i", out / "voz.wav",
         "-i", out / "trilha_impactos.wav", "-filter_complex", audio, "-vf", "ass=legendas_3d.ass",
         "-map", "0:v", "-map", "[a]", "-t", "69", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], cwd=out)
    meta = json.loads(run([PROBE, "-v", "error", "-show_entries", "format=duration:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames",
                           "-of", "json", final]).stdout)
    video = next(s for s in meta["streams"] if s["codec_type"] == "video")
    sound = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    silence = run([FF, "-hide_banner", "-i", final, "-af", "silencedetect=n=-45dB:d=0.25", "-vn", "-f", "null", "-"], check=False)
    report = {
        "duration_s": float(meta["format"]["duration"]), "width": video["width"], "height": video["height"],
        "fps": video["r_frame_rate"], "frames": int(video["nb_frames"]), "video_codec": video["codec_name"],
        "audio_codec": sound["codec_name"], "images": len(set(paths)), "shots": len(counts),
        "shot_frames": counts, "silences_over_250ms": silence.stderr.count("silence_start"),
    }
    (out / "validacao_3d.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not (report["duration_s"] == 69 and report["width"] == 1080 and report["height"] == 1920
            and report["fps"] == "30/1" and report["frames"] == 2070 and report["silences_over_250ms"] == 0):
        raise RuntimeError(f"Validação falhou: {report}")
    print(json.dumps(report, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    render(sys.argv[1])
