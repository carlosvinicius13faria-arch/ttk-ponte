import fs from 'node:fs';

const data = fs.readFileSync('audio_26_76.f32');
const pcm = new Float32Array(data.buffer, data.byteOffset, Math.floor(data.byteLength / 4));
const sr = 11025;
const hop = 220; // 20 ms
const energies = [];
for (let i = 0; i + hop <= pcm.length; i += hop) {
  let sum = 0;
  for (let j = i; j < i + hop; j++) sum += pcm[j] * pcm[j];
  energies.push(Math.sqrt(sum / hop));
}
const flux = energies.map((e, i) => {
  const prev = energies[Math.max(0, i - 2)];
  return Math.max(0, Math.log(1 + 100 * e) - Math.log(1 + 100 * prev));
});
const peaks = [];
for (let i = 3; i < flux.length - 3; i++) {
  if (flux[i] < 0.025) continue;
  if (flux[i] >= Math.max(...flux.slice(i - 3, i + 4))) peaks.push({ t: i * hop / sr, v: flux[i] });
}
peaks.sort((a, b) => b.v - a.v);
const top = peaks.slice(0, 90).sort((a, b) => a.t - b.t);
console.log('onsets seconds relative to 26:');
console.log(top.map(x => `${x.t.toFixed(2)}:${x.v.toFixed(2)}`).join(' '));
let best = [];
for (let bpm = 70; bpm <= 180; bpm += .2) {
  const period = 60 / bpm;
  for (let off = 0; off < period; off += .02) {
    let score = 0;
    for (const p of peaks) {
      const phase = ((p.t - off) / period) % 1;
      const distance = Math.min(Math.abs(phase), 1 - Math.abs(phase));
      if (distance < .1) score += p.v * (1 - distance / .1);
    }
    best.push({ bpm, off, score });
  }
}
best.sort((a, b) => b.score - a.score);
console.log('grid candidates:', best.slice(0, 10).map(x => `${x.bpm.toFixed(1)}@${x.off.toFixed(2)}=${x.score.toFixed(1)}`).join(' '));
