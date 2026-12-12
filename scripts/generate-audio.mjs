#!/usr/bin/env node
/**
 * Procedural stereo WAV audio generator for Remotion explainer videos.
 * Usage:
 *   node generate-audio.mjs --out <dir> [--duration 30] [--mood calm|tech|groove|tension]
 *     [--bpm 96] [--ambience vinyl|rain] [--foley]
 */
import fs from 'node:fs';
import path from 'node:path';

const SAMPLE_RATE = 44100;
const TEMPO = { calm: 96, tech: 120, groove: 100, tension: 84 };

function parseArgs(argv) {
  const opts = { out: './public/audio', duration: 30, mood: 'calm', ambience: 'none', foley: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--out' && argv[i + 1]) {
      opts.out = argv[++i];
    } else if (arg === '--duration' && argv[i + 1]) {
      opts.duration = Number(argv[++i]);
    } else if (arg === '--mood' && argv[i + 1]) {
      opts.mood = argv[++i];
    } else if (arg === '--bpm' && argv[i + 1]) {
      opts.bpm = Number(argv[++i]);
    } else if (arg === '--ambience' && argv[i + 1]) {
      opts.ambience = argv[++i];
    } else if (arg === '--foley') {
      opts.foley = true;
    } else if (arg === '--help') {
      console.log('node generate-audio.mjs [--out dir] [--duration seconds] [--mood calm|tech|groove|tension] [--bpm 40..200] [--ambience none|vinyl|rain] [--foley]');
      process.exit(0);
    } else {
      throw new Error('Unknown or incomplete option: ' + arg);
    }
  }
  if (!Object.hasOwn(TEMPO, opts.mood)) throw new Error('Choose calm, tech, groove or tension.');
  opts.bpm ??= TEMPO[opts.mood];
  if (!(opts.bpm >= 40 && opts.bpm <= 200)) throw new Error('BPM must be between 40 and 200.');
  if (!Number.isFinite(opts.duration) || opts.duration <= 0) throw new Error('Duration must be positive.');
  if (!['none', 'vinyl', 'rain'].includes(opts.ambience)) throw new Error('Choose none, vinyl or rain.');
  return opts;
}

function clamp(v, min, max) {
  return Math.max(min, Math.min(max, v));
}

function writeWavStereo(outDir, filename, left, right) {
  const numSamples = left.length;
  const numChannels = 2;
  const bitsPerSample = 16;
  const byteRate = (SAMPLE_RATE * numChannels * bitsPerSample) / 8;
  const blockAlign = (numChannels * bitsPerSample) / 8;
  const dataSize = numSamples * blockAlign;
  const buffer = Buffer.alloc(44 + dataSize);

  buffer.write('RIFF', 0);
  buffer.writeUInt32LE(36 + dataSize, 4);
  buffer.write('WAVE', 8);
  buffer.write('fmt ', 12);
  buffer.writeUInt32LE(16, 16);
  buffer.writeUInt16LE(1, 20);
  buffer.writeUInt16LE(numChannels, 22);
  buffer.writeUInt32LE(SAMPLE_RATE, 24);
  buffer.writeUInt32LE(byteRate, 28);
  buffer.writeUInt16LE(blockAlign, 32);
  buffer.writeUInt16LE(bitsPerSample, 34);
  buffer.write('data', 36);
  buffer.writeUInt32LE(dataSize, 40);

  let offset = 44;
  for (let i = 0; i < numSamples; i++) {
    const l = Math.round(clamp(left[i], -1, 1) * 32767);
    const r = Math.round(clamp(right[i], -1, 1) * 32767);
    buffer.writeInt16LE(l, offset);
    buffer.writeInt16LE(r, offset + 2);
    offset += 4;
  }

  const fullPath = path.join(outDir, filename);
  fs.writeFileSync(fullPath, buffer);
  return { fullPath, bytes: buffer.length };
}

function generateBgm(outDir, durationSec, mood, bpm) {
  const totalSamples = Math.floor(durationSec * SAMPLE_RATE);
  const left = new Float64Array(totalSamples);
  const right = new Float64Array(totalSamples);

  const chords =
    mood === 'tech' || mood === 'tension'
      ? [
          { root: 110.0, voices: [110.0, 164.81, 196.0, 246.94, 261.63], arp: [220.0, 329.63, 392.0, 493.88, 523.25, 493.88, 392.0, 329.63] },
          { root: 87.31, voices: [87.31, 130.81, 164.81, 220.0, 261.63], arp: [174.61, 261.63, 329.63, 440.0, 523.25, 440.0, 329.63, 261.63] },
          { root: 130.81, voices: [130.81, 196.0, 246.94, 293.66, 329.63], arp: [261.63, 392.0, 493.88, 587.33, 659.25, 587.33, 493.88, 392.0] },
          { root: 98.0, voices: [98.0, 146.83, 164.81, 246.94, 293.66], arp: [196.0, 293.66, 329.63, 493.88, 587.33, 493.88, 329.63, 293.66] },
        ]
      : [
          { root: 146.83, voices: [146.83, 185.0, 220.0, 277.18, 329.63], arp: [293.66, 369.99, 440.0, 554.37, 659.25, 554.37, 440.0, 369.99] },
          { root: 123.47, voices: [123.47, 146.83, 185.0, 220.0, 293.66], arp: [246.94, 293.66, 369.99, 440.0, 587.33, 440.0, 369.99, 293.66] },
          { root: 98.0, voices: [98.0, 123.47, 146.83, 185.0, 220.0], arp: [196.0, 293.66, 369.99, 440.0, 587.33, 440.0, 369.99, 293.66] },
          { root: 110.0, voices: [110.0, 138.59, 164.81, 185.0, 246.94], arp: [220.0, 277.18, 329.63, 369.99, 493.88, 369.99, 329.63, 277.18] },
        ];

  const barDuration = 240 / bpm;
  const decayRate = {tech: 8.2, calm: 5.8, groove: 10, tension: 4}[mood];
  const fadeTime = 0.08;
  const numBars = Math.ceil(durationSec / barDuration);

  for (let barIdx = 0; barIdx < numBars; barIdx++) {
    const chord = chords[barIdx % chords.length];
    const barStartSec = barIdx * barDuration;
    const startSample = Math.max(0, Math.floor((barStartSec - fadeTime * 0.5) * SAMPLE_RATE));
    const endSample = Math.min(
      totalSamples,
      Math.floor((barStartSec + barDuration + fadeTime * 0.5) * SAMPLE_RATE),
    );

    for (let i = startSample; i < endSample; i++) {
      const t = i / SAMPLE_RATE;
      const localT = t - barStartSec;

      let barEnv = 1.0;
      if (localT < fadeTime * 0.5) {
        barEnv = 0.5 * (1 - Math.cos((Math.PI * (localT + fadeTime * 0.5)) / fadeTime));
      } else if (localT > barDuration - fadeTime * 0.5) {
        const tail = barDuration + fadeTime * 0.5 - localT;
        barEnv = clamp(0.5 * (1 - Math.cos((Math.PI * tail) / fadeTime)), 0, 1);
      }

      const breath =
        mood === 'tech'
          ? 0.72 + 0.28 * Math.sin(Math.PI * Math.pow((t * (bpm / 60)) % 1.0, 0.7))
          : 0.84 + 0.16 * Math.sin((2 * Math.PI * localT) / barDuration);

      let padL = 0;
      let padR = 0;
      for (let v = 0; v < chord.voices.length; v++) {
        const freq = chord.voices[v];
        const amp = 0.085 / (1 + v * 0.2);
        const detune = 0.3 + v * 0.04;
        padL +=
          amp *
          (Math.sin(2 * Math.PI * (freq - detune) * localT) +
            0.2 * Math.sin(2 * Math.PI * 2 * (freq - detune) * localT));
        padR +=
          amp *
          (Math.sin(2 * Math.PI * (freq + detune) * localT) +
            0.2 * Math.sin(2 * Math.PI * 2 * (freq + detune) * localT));
      }

      const beat = (localT + barDuration) * 4 / barDuration;
      const sub = 0.15 * Math.sin(2 * Math.PI * chord.root * 0.5 * localT);
      left[i] += barEnv * (padL * breath + sub);
      right[i] += barEnv * (padR * breath + sub);
      if (mood === 'groove' || mood === 'tension') {
        const age = (beat % 1) * barDuration / 4;
        const kick = Math.sin(2 * Math.PI * (54 * age + 2.1 * (1 - Math.exp(-48 * age))));
        const backbeat = Math.floor(beat) % 2 === 1;
        const bass = Math.sin(Math.PI * chord.root * localT);
        let rhythm = 0.34 * kick * Math.exp(-16 * age);
        if (mood === 'tension') {
          rhythm = 0.26 * bass * Math.exp(-9 * age) + 0.12 * kick * Math.exp(-18 * age);
        } else if (backbeat) {
          rhythm = 0.17 * Math.sin(2 * Math.PI * 354 * age) * Math.exp(-48 * age);
        }
        left[i] += rhythm * barEnv;
        right[i] += rhythm * barEnv;
      }
    }

    const stepDur = barDuration / 8;
    for (let step = 0; step < 8; step++) {
      if (mood === 'tension' && step !== 0 && step !== 6) continue;
      const swing = mood === 'groove' && step % 2 === 1 ? 0.14 : 0;
      const noteStartSec = barStartSec + (step + swing) * stepDur;
      if (noteStartSec >= durationSec) continue;
      const noteFreq = chord.arp[step] * (mood === 'tension' ? 0.5 : 1);
      const noteDur = mood === 'tech' ? 0.38 : 0.55;
      const nStart = Math.floor(noteStartSec * SAMPLE_RATE);
      const nEnd = Math.min(totalSamples, Math.floor((noteStartSec + noteDur) * SAMPLE_RATE));
      const pan = 0.5 + 0.25 * Math.sin(step * 0.85);

      for (let i = nStart; i < nEnd; i++) {
        const nt = (i - nStart) / SAMPLE_RATE;
        const attack = Math.min(1, nt / 0.01);
        const decay = Math.exp(-nt * decayRate);
        const tone =
          0.085 *
          attack *
          decay *
          (Math.sin(2 * Math.PI * noteFreq * nt) +
            0.18 * Math.sin(2 * Math.PI * noteFreq * 2 * nt) * Math.exp(-nt * 10));
        left[i] += tone * (1 - pan * 0.45);
        right[i] += tone * (0.55 + pan * 0.45);
      }
    }
  }

  const fadeInSec = Math.min(1.5, durationSec * 0.25);
  const fadeOutSec = Math.min(2.0, durationSec * 0.35);
  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    const fadeIn = clamp(t / fadeInSec, 0, 1);
    const fadeOut = clamp((durationSec - t) / fadeOutSec, 0, 1);
    const env = fadeIn * fadeOut;

    left[i] = Math.tanh(left[i] * env * 1.1) * 0.66;
    right[i] = Math.tanh(right[i] * env * 1.1) * 0.66;
  }

  return writeWavStereo(outDir, 'bgm.wav', left, right);
}

function generateStep(outDir) {
  const totalSamples = Math.floor(0.14 * SAMPLE_RATE);
  const left = new Float64Array(totalSamples);
  const right = new Float64Array(totalSamples);
  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    const env = Math.min(1, t / 0.003) * Math.exp(-t * 36);
    const sample = clamp(
      env * (0.5 * Math.sin(2 * Math.PI * 660 * t) + 0.18 * Math.sin(2 * Math.PI * 1320 * t) * Math.exp(-t * 50)),
      -0.68,
      0.68,
    );
    left[i] = sample;
    right[i] = sample;
  }
  return writeWavStereo(outDir, 'step.wav', left, right);
}

function generateLock(outDir) {
  const durationSec = 0.42;
  const totalSamples = Math.floor(durationSec * SAMPLE_RATE);
  const left = new Float64Array(totalSamples);
  const right = new Float64Array(totalSamples);
  const notes = [
    { freq: 1174.66, delay: 0.0, amp: 0.28, pan: -0.18 },
    { freq: 1479.98, delay: 0.022, amp: 0.24, pan: 0.0 },
    { freq: 1760.0, delay: 0.044, amp: 0.22, pan: 0.18 },
  ];
  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    let sL = 0;
    let sR = 0;
    for (const n of notes) {
      if (t < n.delay) continue;
      const nt = t - n.delay;
      const tone = n.amp * Math.min(1, nt / 0.007) * Math.exp(-nt * 8.2) * Math.sin(2 * Math.PI * n.freq * nt);
      sL += tone * (1 - n.pan * 0.45);
      sR += tone * (1 + n.pan * 0.45);
    }
    const tail = clamp((durationSec - t) / 0.06, 0, 1);
    left[i] = clamp(sL * tail, -0.68, 0.68);
    right[i] = clamp(sR * tail, -0.68, 0.68);
  }
  return writeWavStereo(outDir, 'lock.wav', left, right);
}

function generateClick(outDir) {
  const totalSamples = Math.floor(0.12 * SAMPLE_RATE);
  const left = new Float64Array(totalSamples);
  const right = new Float64Array(totalSamples);
  let seed = 13579;
  let prevNoise = 0;
  let phase = 0;
  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const white = (seed / 0xffffffff) * 2 - 1;
    const hp = white - prevNoise * 0.85;
    prevNoise = white;
    const transient = t < 0.006 ? hp * Math.exp(-t * 450) * 0.28 : 0;
    const freq = 520 + 730 * Math.exp(-t / 0.015);
    phase += (2 * Math.PI * freq) / SAMPLE_RATE;
    const body = Math.sin(phase) * Math.min(1, t / 0.0015) * Math.exp(-t * 68) * 0.58;
    const sample = clamp(transient + body, -0.72, 0.72);
    left[i] = sample;
    right[i] = sample;
  }
  return writeWavStereo(outDir, 'click.wav', left, right);
}

function generateWhoosh(outDir) {
  const durationSec = 0.65;
  const totalSamples = Math.floor(durationSec * SAMPLE_RATE);
  const left = new Float64Array(totalSamples);
  const right = new Float64Array(totalSamples);
  let seedL = 24681357;
  let seedR = 98765431;
  let lpL = 0;
  let lpR = 0;
  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    const norm = t / durationSec;
    const env = Math.pow(Math.sin(Math.PI * norm), 1.45);
    const cutoff = 180 + 1420 * Math.sin(Math.PI * norm);
    const alpha = clamp((2 * Math.PI * cutoff) / (SAMPLE_RATE + 2 * Math.PI * cutoff), 0.01, 0.8);
    seedL = (seedL * 1664525 + 1013904223) >>> 0;
    seedR = (seedR * 1664525 + 1013904223) >>> 0;
    lpL += alpha * ((seedL / 0xffffffff) * 2 - 1 - lpL);
    lpR += alpha * ((seedR / 0xffffffff) * 2 - 1 - lpR);
    const shimmer = 0.06 * Math.sin(2 * Math.PI * (140 + 180 * norm) * t);
    left[i] = clamp((lpL * 0.65 + shimmer) * env, -0.7, 0.7);
    right[i] = clamp((lpR * 0.65 + shimmer) * env, -0.7, 0.7);
  }
  return writeWavStereo(outDir, 'whoosh.wav', left, right);
}

// Separate stems let a scene mute the room or keep a transient on an exact frame.
function generateTexture(outDir, texture, duration) {
  const length = Math.floor(duration * SAMPLE_RATE);
  const left = new Float64Array(length);
  const right = new Float64Array(length);
  let seed = 713;
  function noise() {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return 2 * seed / 0xffffffff - 1;
  }
  const ambience = texture === 'rain' || texture === 'vinyl';
  for (const channel of [left, right]) {
    let low = 0;
    let last = 0;
    let crackle = 0;
    for (let i = 0; i < length; i++) {
      const t = i / SAMPLE_RATE;
      const white = noise();
      low += .12 * (white - low);
      const high = white - last;
      last = white;
      let value;
      if (texture === 'vinyl') {
        crackle = noise() > 0.9994 ? white * .38 : crackle * .91;
        value = .032 * high + crackle;
      } else if (texture === 'rain') {
        value = (.38 * low + .035 * high) * (.77 + .18 * Math.sin(t * 1.3));
      } else if (texture === 'paper') {
        const rustle = Math.sin(Math.PI * t / duration) ** 2;
        value = rustle * (.46 * low + .06 * high) * (.8 + .2 * Math.cos(64 * t));
      } else {
        const body = Math.sin(2 * Math.PI * (78 * t + 1.5 * (1 - Math.exp(-50 * t))));
        value = .58 * body * Math.exp(-21 * t) + .17 * white * Math.exp(-95 * t);
      }
      const fade = ambience ? Math.min(1, t / .2, (duration - t) / .35) : 1;
      channel[i] = value * fade;
    }
  }
  return writeWavStereo(outDir, ambience ? 'ambience.wav' : texture + '.wav', left, right);
}

const opts = parseArgs(process.argv.slice(2));
const outDir = path.resolve(opts.out);
fs.mkdirSync(outDir, { recursive: true });

const results = [
  generateBgm(outDir, opts.duration, opts.mood, opts.bpm),
  generateStep(outDir),
  generateLock(outDir),
  generateClick(outDir),
  generateWhoosh(outDir),
];

if (opts.ambience !== 'none') results.push(generateTexture(outDir, opts.ambience, opts.duration));
if (opts.foley) {
  results.push(generateTexture(outDir, 'paper', .38), generateTexture(outDir, 'thump', .32));
}
for (const res of results) {
  console.log(`Generated ${path.basename(res.fullPath)} (${res.bytes} bytes)`);
}
