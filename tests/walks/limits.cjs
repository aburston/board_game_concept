// However much is sounded at once, nothing is distorted.
//
// Eight fights at one moment, and a win over them, are rendered through the
// way out with every volume at its highest, and no sample reaches full scale.

const { walk, check, signIn } = require('./walk.cjs');

walk(async (page, { base, username, password }) => {
  await signIn(page, base, username, password);
  const { peak, heard } = await page.evaluate(async () => {
    const { sound, wayOut } = await import('/static/voices.js');
    const { SOUNDS } = await import('/static/sounds.js');
    const context = new OfflineAudioContext(2, 48000 * 2, 48000);
    const out = wayOut(context, ['effects']);
    const names = [...Array(8).fill('explosion'), ...Array(8).fill('strike'),
                   'flag', 'won'];
    for (const name of names) {
      for (const each of SOUNDS[name]) {
        sound(context, out.into.effects, 0.1 + each.at / 1000,
              { ...each, length: each.for / 1000 });
      }
    }
    const data = (await context.startRendering()).getChannelData(0);
    let top = 0;
    let power = 0;
    for (const sample of data) {
      top = Math.max(top, Math.abs(sample));
      power += sample * sample;
    }
    return { peak: top, heard: Math.sqrt(power / data.length) };
  });
  check(peak < 1, `the loudest sample is ${peak}`);
  check(heard > 0.01, `there is next to nothing to hear: ${heard}`);
  console.log(JSON.stringify({ peak, heard }));
});
