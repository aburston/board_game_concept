// What the soundtrack plays to in a test, in the place of `sound.js` and
// `voices.js`: what is sounded is put down in `played`, with the node it went
// out by, and a node knows when it was closed.

const node = () => {
  const made = { closed: Infinity, connect() {}, disconnect() {} };
  const param = () => ({
    value: 0,
    cancelScheduledValues() {},
    setValueAtTime() {},
    linearRampToValueAtTime() {},
    setTargetAtTime(to, at) { if (to === 0) made.closed = at; },
  });
  return Object.assign(made, { gain: param(), Q: param(),
                               frequency: param() });
};

export const context = { state: 'running', currentTime: 0, createGain: node,
                         createBiquadFilter: node };
export const volumes = { off: false, music: 1, effects: 1 };
export const audio = () => ({ context, into: { music: {} } });
export const audioTime = (at) => at / 1000;
export const pageTime = (at) => at * 1000;
export const whenSounded = () => {};

export const played = [];
export const sound = (_context, out, time, { part, note, length, gain }) =>
  played.push({ at: Math.round(time * 1000), out, part, note, length, gain });
