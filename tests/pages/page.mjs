// What the tests of the page's files share: the files as text, and enough of a
// browser for the modules that ask for one.

import assert from 'node:assert/strict';
import fs from 'node:fs';
import { registerHooks } from 'node:module';

const ROOT = new URL('../../', import.meta.url);

/** A file of the repository as text, by its path from the top. */
export const text = (path) => fs.readFileSync(new URL(path, ROOT), 'utf8');

/** The names in a folder of the repository. */
export const names = (path) => fs.readdirSync(new URL(path, ROOT));

/** One of the page's files as text. */
export const source = (name) => text(`pages/${name}`);

/** The page's modules, by name. */
export const MODULES = names('pages').filter((name) => name.endsWith('.js'));

/** What each line of a file of `blood/testdata` holds. */
export const recorded = (name) => text(`blood/testdata/${name}`).trim()
  .split('\n').map((line) => JSON.parse(line));

/** Every match of a pattern, without the whole of it: its groups alone. */
export const found = (pattern, said) => [...said.matchAll(pattern)]
  .map((match) => match.slice(1));

/** Hold that a source says each of these. */
export function has(said, ...wanted) {
  for (const each of wanted) {
    assert.ok(said.includes(each), `${each} should be there`);
  }
}

/** Hold that a source says none of these. */
export function lacks(said, ...gone) {
  for (const each of gone) {
    assert.ok(!said.includes(each), `${each} should not be there`);
  }
}

/** How many times one text is in another. */
export const count = (said, each) => said.split(each).length - 1;

/** A source from one text to the next after it. */
export function between(said, from, to) {
  has(said, from, to);
  return said.slice(said.indexOf(from), said.indexOf(to));
}

/**
 * One function's source, by matching its braces.
 *
 * The count starts at the body, past the parameter list, so a function that
 * destructures its argument is lifted whole.
 */
export function functionOf(said, name) {
  const start = said.indexOf(`function ${name}(`);
  assert.ok(start >= 0, `there is no ${name}`);
  const end = (from, opens, closes) => {
    let depth = 0;
    for (let at = from; at < said.length; at += 1) {
      if (said[at] === opens) depth += 1;
      else if (said[at] === closes) {
        depth -= 1;
        if (depth === 0) return at;
      }
    }
    throw new Error(`${name} has unbalanced ${opens}${closes}`);
  };
  return said.slice(start, end(end(start, '(', ')'), '{', '}') + 1);
}

/** The relative luminance WCAG 2 defines. */
export function light(colour) {
  const [red, green, blue] = [1, 3, 5].map((at) => {
    const part = parseInt(colour.slice(at, at + 2), 16) / 255;
    return part <= 0.04045 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

// --- a browser's stand-ins

/** The page's clock, which a test sets, what was marked on it, and what is to
    be called every so often. */
export const clock = { at: 0, marks: [], look: null };

/** Whether this reader asks for stillness. */
export const reader = { still: false };

// elements that keep what they were given
class Made {
  constructor(tag) {
    this.tag = tag;
    this.attributes = {};
    this.children = [];
    this.dataset = {};
    this.style = {};
    this.heard = [];
    this.classList = { add: (name) => {
      this.attributes.class = `${this.attributes.class || ''} ${name}`;
    } };
  }

  setAttribute(name, value) { this.attributes[name] = value; }

  append(...held) { this.children.push(...held); }

  addEventListener(name) { this.heard.push(name); }
}

globalThis.document = {
  createElementNS: (space, tag) => new Made(tag),
  createElement: (tag) => new Made(tag),
  addEventListener() {},
};
globalThis.window = {
  matchMedia: () => ({ matches: reader.still }),
  setInterval: (call) => { clock.look = call; return 1; },
  clearInterval: () => { clock.look = null; },
};
Object.defineProperty(globalThis, 'performance', { value: {
  now: () => clock.at,
  mark: (name, { startTime }) => clock.marks.push([name, startTime]),
} });

// the soundtrack, where it is asked for with a `?`, plays to a stand-in
registerHooks({
  resolve(name, context, next) {
    const stands = ['./sound.js', './voices.js'].includes(name)
      && /\/soundtrack\.js\?/.test(context.parentURL || '');
    return stands ? next('./audio.mjs', { ...context,
                                          parentURL: import.meta.url })
      : next(name, context);
  },
});
