// Node 22 takes a folder it is told to test for a program, and runs this. The
// files are read one after another into one process: each begins its tests
// from nothing, so none is the worse for the one before it.

const { readdirSync } = require('node:fs');

(async () => {
  for (const name of readdirSync(__dirname).sort()) {
    if (name.endsWith('.test.mjs')) await import(`./${name}`);
  }
})();
