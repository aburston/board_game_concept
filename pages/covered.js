// Whether settings is open over the screen.
//
// Held apart from what opens it, so that what has to wait for it, or to leave
// the keyboard alone while it is up, asks here and needs nothing of settings.

let up = false;
let waiting = [];

/** Whether something is open over the screen. */
export const isCovered = () => up;

/** Say that it is, or that it no longer is. */
export function cover(now) {
  up = now;
  if (up) return;
  const woken = waiting;
  waiting = [];
  for (const wake of woken) wake();
}

/** Until the screen can be seen again. */
export const uncovered = () => new Promise((wake) => {
  if (up) waiting.push(wake);
  else wake();
});
