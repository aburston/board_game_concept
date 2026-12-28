// The volume controls, which are on the settings screen, the key that silences,
// and the sound of whatever is pressed.

import { state, element, button, relabel } from './app.js';
import { canSound, play, setVolumes, start, volumes } from './sound.js';

/** Whether nothing is to be heard, and how that is said. */
export const soundOff = () => volumes.off || !canSound();
export const soundIs = () => (!canSound() ? 'not available'
  : volumes.off ? 'off' : 'on');

let box = null;        // the controls, once they are made
let told = () => {};   // who else shows whether sound is on

/** Have `tell` called whenever sound may have been turned off or on. */
export function onSound(tell) {
  told = tell;
  tell();
}

/** Say what is so now, on the controls and wherever else it is shown. */
function show() {
  told();
  if (!box) return;
  const off = box.querySelector('.sound-switch');
  relabel(off, soundOff() ? 'sound-off' : 'sound', !canSound()
    ? 'SOUND IS NOT AVAILABLE' : `SOUND ${soundIs().toUpperCase()}`);
  off.disabled = !canSound();
  off.setAttribute('aria-pressed', String(!soundOff()));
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

/** The controls: a switch for all of it, and a volume for each kind. */
export function soundControls() {
  box = element('div', { class: 'sound-controls' });
  box.append(button('sound', 'SOUND', () => turnOff(!volumes.off),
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
  show();
  return box;
}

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
  if (key.toLowerCase() === 'm' && state.account && !target.matches(TYPED)) {
    turnOff(!volumes.off);
  }
}, true);
