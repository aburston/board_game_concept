// The voices of a games console of forty years ago, made with Web Audio.
//
// Three pulses, a triangle in steps, a smooth one for what is held long, and
// noise from a shift register: nothing is recorded. Everything here is handed the audio context it is to work in,
// so that a sound can as well be rendered to be measured as played.

const pulse = (share) => Array.from({ length: 32 },
                                    (_, at) => (at < share * 32 ? 1 : -1));

// a wave of 32 steps each, as the console held them
const WAVES = {
  pulse12: pulse(1 / 8),
  pulse25: pulse(1 / 4),
  pulse50: pulse(1 / 2),
  triangle: Array.from({ length: 32 }, (_, at) => (
    (at < 16 ? at : 31 - at) * 2 - 15) / 15),
};

// how many times a second a console could change a note
const FRAME = 1 / 60;

/** What is made once for a context and used by every note in it. */
const made = new WeakMap();

function waveOf(context, samples) {
  // as many harmonics as the steps are made of
  const count = 40;
  const real = new Float32Array(count);
  const imag = new Float32Array(count);
  for (let harmonic = 1; harmonic < count; harmonic += 1) {
    // each step is held and not a spike, which is what makes the high ones
    // quiet. Without it the 31st is as loud as the note, and whistles
    const width = (Math.PI * harmonic) / samples.length;
    const share = (2 * Math.sin(width)) / width / samples.length;
    samples.forEach((sample, at) => {
      const angle = (2 * Math.PI * harmonic * (at + 0.5)) / samples.length;
      real[harmonic] += sample * Math.cos(angle) * share;
      imag[harmonic] += sample * Math.sin(angle) * share;
    });
  }
  return context.createPeriodicWave(real, imag,
                                    { disableNormalization: true });
}

/**
 * A triangle with no steps in it, as loud as the other. The steps leave a trace
 * at 31 and 33 times the note, and under a low note held for long that is heard
 * as a whine of its own.
 */
function smoothOf(context) {
  const count = 16;
  const real = new Float32Array(count);
  for (let harmonic = 1; harmonic < count; harmonic += 2) {
    real[harmonic] = -8 / (Math.PI * harmonic) ** 2;
  }
  return context.createPeriodicWave(real, new Float32Array(count),
                                    { disableNormalization: true });
}

function noiseOf(context) {
  const length = 32767;
  const held = 4;
  const buffer = context.createBuffer(1, length * held, context.sampleRate);
  const data = buffer.getChannelData(0);
  let register = 1;
  for (let at = 0; at < length; at += 1) {
    /* eslint-disable-next-line no-bitwise */
    register = (register >> 1) | (((register ^ (register >> 1)) & 1) << 14);
    data.fill(register % 2 ? 1 : -1, at * held, (at + 1) * held);
  }
  return buffer;
}

function partsOf(context) {
  if (!made.has(context)) {
    made.set(context, {
      noise: noiseOf(context),
      waves: {
        ...Object.fromEntries(Object.entries(WAVES).map(
          ([name, samples]) => [name, waveOf(context, samples)])),
        smooth: smoothOf(context),
      },
    });
  }
  return made.get(context);
}

const pitch = (note) => 440 * 2 ** ((note - 69) / 12);

/**
 * Sound one note into `out` at `time`, in the context's own seconds.
 *
 * `voice` is a wave's name, `smooth` or `noise`; `note` its pitch, 69 being A above
 * middle C, and `to` one to slide to; `length` in seconds, `gain` from 0 to 1,
 * and `hold` how much of its length it stays loud before it dies away.
 * `detune` is in hundredths of a semitone.
 */
export function sound(context, out, time, { voice, note, to, length, gain,
                                            hold = 0, detune = 0 }) {
  const { noise, waves } = partsOf(context);
  const level = context.createGain();
  let source;
  let set;
  if (voice === 'noise') {
    source = context.createBufferSource();
    source.buffer = noise;
    source.loop = true;
    set = (value, at) => source.playbackRate.setValueAtTime(
      2 ** ((value - 69) / 12), at);
  } else {
    source = context.createOscillator();
    source.setPeriodicWave(waves[voice]);
    if (detune) source.detune.value = detune;
    set = (value, at) => source.frequency.setValueAtTime(pitch(value), at);
  }
  set(note, time);
  if (to !== undefined) {
    const steps = Math.max(Math.round(length / FRAME), 1);
    for (let step = 1; step < steps; step += 1) {
      set(note + ((to - note) * step) / steps, time + step * FRAME);
    }
  }
  const fades = time + length * hold;
  level.gain.setValueAtTime(gain, time);
  level.gain.setValueAtTime(gain, fades);
  level.gain.exponentialRampToValueAtTime(gain / 500, time + length);
  source.connect(level);
  level.connect(out);
  source.start(time);
  source.stop(time + length);
  source.onended = () => { level.disconnect(); };
}

/**
 * The way out of a context: a place for each kind of sound with a volume of
 * its own, then one switch for all of them, and a limiter, so that however
 * much is sounded at once it never distorts.
 */
export function wayOut(context, kinds) {
  const master = context.createGain();
  const limiter = context.createDynamicsCompressor();
  limiter.threshold.value = -12;
  limiter.knee.value = 0;
  limiter.ratio.value = 20;
  limiter.attack.value = 0.001;
  limiter.release.value = 0.12;
  // the limiter makes up for what it takes, and a blow begins before it acts
  const last = context.createGain();
  last.gain.value = 0.55;
  master.connect(limiter);
  limiter.connect(last);
  last.connect(context.destination);
  const into = {};
  for (const kind of kinds) {
    into[kind] = context.createGain();
    into[kind].connect(master);
  }
  return { master, into };
}
