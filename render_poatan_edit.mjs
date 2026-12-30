import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const root = process.cwd();
const ffmpeg = path.join(root, 'node_modules', 'ffmpeg-static', 'ffmpeg.exe');
const video = 'C:\\Users\\Bruno\\Downloads\\YTSave.to_YouTube_Media_QXhV_Y3TIF0_Alex-Pereira-s-Most-BRUTAL-UFC-Knockouts-UFC335_002_720p.mp4';
const music = 'C:\\Users\\Bruno\\Downloads\\YTSave.to_YouTube_Media_4Fil6MRi5HA_lsxwn-Aura-Slowed-Reverb_008_128k.m4a';
const output = path.join(root, process.argv.includes('--preview') ? 'poatan_preview.mp4' : 'poatan_dark_edit_50s.mp4');

const cuts = [0, 8.76, 16.52, 24.13, 31.65, 40.27, 50];
const source = [2.42, 39.30, 72.30, 167.00, 195.00, 243.20];
const impacts = [2.83, 9.96, 21.27, 27.80, 35.50, 45.60];

function writeImpactWav() {
  const rate = 44100, length = 50 * rate;
  const samples = new Float32Array(length);
  let random = 123456789;
  for (const hit of impacts) {
    const start = Math.round(hit * rate);
    const count = Math.round(0.42 * rate);
    let phase = 0;
    for (let i = 0; i < count && start + i < length; i++) {
      const t = i / rate;
      phase += 2 * Math.PI * (88 - 48 * Math.min(1, t / 0.42)) / rate;
      random = (1664525 * random + 1013904223) >>> 0;
      const hiss = (random / 0xffffffff * 2 - 1) * 0.13 * Math.exp(-42 * t);
      samples[start + i] += 0.62 * Math.sin(phase) * Math.exp(-12 * t) + hiss;
    }
  }
  const wav = Buffer.alloc(44 + length * 2);
  wav.write('RIFF', 0); wav.writeUInt32LE(wav.length - 8, 4);
  wav.write('WAVEfmt ', 8); wav.writeUInt32LE(16, 16);
  wav.writeUInt16LE(1, 20); wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(rate, 24); wav.writeUInt32LE(rate * 2, 28);
  wav.writeUInt16LE(2, 32); wav.writeUInt16LE(16, 34);
  wav.write('data', 36); wav.writeUInt32LE(length * 2, 40);
  for (let i = 0; i < length; i++)
    wav.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(samples[i] * 32767))), 44 + i * 2);
  fs.writeFileSync(path.join(root, 'poatan_impacts.wav'), wav);
}

fs.copyFileSync('C:\\Windows\\Fonts\\impact.ttf', path.join(root, 'impact.ttf'));
writeImpactWav();

const graph = [];
for (let i = 0; i < source.length; i++) {
  const duration = (cuts[i + 1] - cuts[i]).toFixed(2);
  graph.push(`[0:v]trim=start=${source[i].toFixed(2)}:duration=${duration},setpts=PTS-STARTPTS,fps=25[v${i}]`);
}
graph.push(`${source.map((_, i) => `[v${i}]`).join('')}concat=n=${source.length}:v=1:a=0,split=2[bg0][fg0]`);
graph.push('[bg0]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,hue=s=0,boxblur=22:2,eq=brightness=-0.30:contrast=1.28[bg]');
graph.push("[fg0]crop=720:720:x='if(between(t,31.65,40.27),200,280)':y=0,scale=720:720:flags=lanczos,hue=s=0,eq=contrast=1.44:brightness=-0.075:gamma=0.90,unsharp=5:5:0.65[fg]");
graph.push('[bg][fg]overlay=0:280:shortest=1,drawbox=x=0:y=273:w=720:h=4:color=white@0.55:t=fill,drawbox=x=0:y=1002:w=720:h=4:color=white@0.55:t=fill[frame]');
graph.push("[frame]drawtext=fontfile=impact.ttf:text=POATAN:fontcolor=white@0.9:fontsize=106:x=(w-text_w)/2:y=95:shadowcolor=black:shadowx=4:shadowy=4:enable='between(t,0,3.6)',drawtext=fontfile=impact.ttf:text=CHAMA:fontcolor=white@0.9:fontsize=94:x=(w-text_w)/2:y=1060:shadowcolor=black:shadowx=4:shadowy=4:enable='between(t,47.2,50)'[titled]");
let last = 'titled';
for (let i = 0; i < impacts.length; i++) {
  const next = `flash${i}`;
  graph.push(`[${last}]drawbox=x=0:y=0:w=iw:h=ih:color=white@0.43:t=fill:enable='between(t,${(impacts[i]-0.04).toFixed(2)},${(impacts[i]+0.04).toFixed(2)})'[${next}]`);
  last = next;
}
graph.push(`[${last}]noise=alls=7:allf=t,vignette=PI/5,format=yuv420p[v]`);
graph.push('[1:a]atrim=start=26:end=76,asetpts=PTS-STARTPTS,volume=1.0[m]');
graph.push('[2:a]volume=0.42[s]');
graph.push('[m][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]');

const args = [
  '-hide_banner', '-y', '-loglevel', 'info',
  '-i', video, '-i', music, '-i', path.join(root, 'poatan_impacts.wav'),
  '-filter_complex', graph.join(';'),
  '-map', '[v]', '-map', '[a]',
  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-r', '25',
  '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
  '-t', process.argv.includes('--preview') ? '12' : '50', output,
];
const run = spawnSync(ffmpeg, args, { stdio: 'inherit', cwd: root });
process.exit(run.status ?? 1);
