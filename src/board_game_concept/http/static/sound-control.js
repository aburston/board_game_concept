// The speaker button and what it opens, the key that silences, and the sound
// of whatever is pressed.
//
// The panel is in the page and not on a screen: every screen is replaced
// whenever anything changes, and a slider replaced under the hand moving it
// would be let go of. So is the button in the page's heading. A level hides
// that heading and draws a button of its own, which is why there may be two.

import { state, element, button } from './app.js';
import { markPicture } from './sprites.js';
import { canSound, play, setVolumes, start, volumes } from './sound.js';

const panel = () => document.getElementById('sound-panel');
const buttons = () => document.querySelectorAll('.speaker');

const silent = () => volumes.off || !canSound();
const says = () => (!canSound() ? 'not available' : volumes.off ? 'off' : 'on');

function dress(node) {
  node.replaceChildren(markPicture(silent() ? 'speakerOff' : 'speakerOn'));
  node.setAttribute('aria-label', `sound: ${says()}`);
  node.title = canSound() ? `Sound is ${says()} (M)`
    : 'This browser can make no sound';
  node.setAttribute('aria-expanded', String(!panel().hidden));
}

/** Say what is so now, on every button there is and in the panel. */
function show() {
  buttons().forEach(dress);
  const box = panel();
  box.querySelector('.sound-switch').textContent = !canSound()
    ? 'SOUND IS NOT AVAILABLE' : `SOUND ${says().toUpperCase()}`;
  box.querySelector('.sound-switch').disabled = !canSound();
  box.querySelector('.sound-switch').setAttribute(
    'aria-pressed', String(!silent()));
  for (const slider of box.querySelectorAll('input')) {
    const percent = Math.round(volumes[slider.name] * 100);
    slider.disabled = !canSound();
    if (document.activeElement !== slider) slider.value = percent;
    slider.setAttribute('aria-valuetext', `${percent} percent`);
  }
}

function turnOff(off) {
  setVolumes({ off });
  show();
  // coming back is heard, which is how it is known to have
  if (!off) play('choose');
}

const KINDS = [['music', 'Music'], ['effects', 'Effects']];

function build() {
  const box = panel();
  box.append(button('', () => turnOff(!volumes.off),
                    { class: 'sound-switch', 'data-sound': 'none' }));
  for (const [kind, name] of KINDS) {
    const slider = element('input', { type: 'range', min: 0, max: 100, step: 5,
                                      name: kind });
    slider.addEventListener('input', () => {
      setVolumes({ [kind]: Number(slider.value) / 100 });
      show();
    });
    // and what it is now, once it is let go
    if (kind === 'effects') {
      slider.addEventListener('change', () => play('strike'));
    }
    box.append(element('label', {}, name, slider));
  }
  // where there is a keyboard to press it on: `keys` is not shown to a finger
  box.append(element('p', { class: 'keys small muted' },
    element('kbd', {}, 'M'), ' turns it off and on'));
}


function close(back) {
  if (panel().hidden) return;
  panel().hidden = true;
  show();
  if (!back) return;
  // the button may have been drawn again since
  const node = [...buttons()].find((each) => each.getClientRects().length);
  if (node) node.focus();
}

function open(node) {
  const box = panel();
  box.hidden = false;
  box.style.top = `${node.getBoundingClientRect().bottom + 4}px`;
  show();
  box.querySelector('button:enabled, input:enabled')?.focus();
}

/** The speaker button, for a heading. */
export function speakerButton() {
  const node = button('', () => (panel().hidden ? open(node) : close(true)),
                      { class: 'speaker', 'data-focus': 'sound',
                        'aria-controls': 'sound-panel' });
  dress(node);
  return node;
}

/** Whether the keyboard is in the panel, whatever is drawn under it. */
export const inPanel = (node) => Boolean(node && node.closest
  && node.closest('#sound-panel'));

/** Put the panel away: the screen it was opened on is gone. */
export const putSoundAway = () => close(false);

// --- what is pressed is heard
//
// One listener, since a key raises a click on a button as a pointer does. A
// thing that is chosen rather than done says whether it is by `aria-pressed`,
// and what means something else names its sound in `data-sound`.

const PRESSED = '[data-sound], button, a[href], summary, [role="button"]';

function soundOf(node) {
  if (node.disabled) return null;
  if (node.dataset.sound) return node.dataset.sound;
  return node.hasAttribute('aria-pressed') || node.matches('[role="button"]')
    ? 'choose' : 'press';
}

function hear(node) {
  const name = node && soundOf(node);
  if (name && name !== 'none') play(name);
}

const TYPED = 'textarea, select, input:not([type="range"], [type="checkbox"])';

for (const kind of ['pointerdown', 'pointerup', 'keydown', 'click']) {
  document.addEventListener(kind, start, true);
}
document.addEventListener('click', (event) => {
  hear(event.target.closest(PRESSED));
}, true);
document.addEventListener('change', (event) => {
  if (event.target.matches('select, [type="checkbox"]')) play('choose');
}, true);
document.addEventListener('keydown', (event) => {
  const { target, key } = event;
  if (event.ctrlKey || event.metaKey || event.altKey || event.repeat) return;
  // what is only made to be like a button raises no click of its own
  if ((key === 'Enter' || key === ' ')
      && target.matches('[data-sound], [role="button"]')
      && !target.matches('button, a, input')) hear(target);
  if (key === 'Escape' && !panel().hidden) {
    close(true);
    event.stopPropagation();
  }
  if (key.toLowerCase() === 'm' && state.account && !target.matches(TYPED)) {
    turnOff(!volumes.off);
  }
}, true);
document.addEventListener('pointerdown', (event) => {
  if (!inPanel(event.target) && !event.target.closest('.speaker')) close(false);
}, true);

build();
document.getElementById('speaker').append(speakerButton());
show();
