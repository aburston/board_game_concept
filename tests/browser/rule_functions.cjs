// The rule editor's pure functions, run outside a browser.
//
// `rules.js` and the pictures it imports are copied to where Node will load
// them as modules and its functions are called with what is given on the standard input:
// the vocabulary as the server serves it and a list of rules. What comes
// back is JSON for `tests/test_rule_editor.py` to hold against the server's
// own words.

const fs = require('fs');
const os = require('os');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'rules-'));
  const copy = path.join(folder, 'rules.js');
  fs.writeFileSync(path.join(folder, 'package.json'), '{"type": "module"}');
  for (const name of ['rules.js', 'sprites.js']) {
    fs.copyFileSync(path.join(path.dirname(process.argv[2]), name),
                    path.join(folder, name));
  }
  const rules = await import(pathToFileURL(copy).href);
  const asked = JSON.parse(fs.readFileSync(0, 'utf8'));
  const { vocabulary } = asked;
  const list = asked.rules;

  const every = vocabulary.conditions.map((entry) => ['when', entry])
    .concat(vocabulary.actions.map((entry) => ['do', entry]));
  const answer = {
    sentences: list.map((rule) => rules.sentence(vocabulary, rule)),
    words: every.map(([side, entry]) => rules.words(
      vocabulary, side, rules.partFor(entry, {}, vocabulary.squads))),
    defaults: every.map(([, entry]) => rules.partFor(
      entry, {}, vocabulary.squads)),
    first: rules.firstRule(vocabulary),
    up: rules.moved(list, 1, -1),
    down: rules.moved(list, 0, 1),
    offTheTop: rules.moved(list, 0, -1),
    offTheEnd: rules.moved(list, list.length - 1, 1),
    without: rules.without(list, 0),
    replaced: rules.withPart(list, 0, 'do', { id: 'hold' }),
    untouched: list,
    suits: asked.suits.map(([side, id, value]) => rules.suits(
      rules.entryOf(vocabulary, side, id), value)),
    kept: asked.kept.map(([side, id, value]) => rules.partFor(
      rules.entryOf(vocabulary, side, id), { value })),
    parts: asked.parts.map(([side, id, was]) => rules.partFor(
      rules.entryOf(vocabulary, side, id), was, vocabulary.squads)),
    gone: asked.gone.map((part) => rules.goneSaid(vocabulary, part)),
    warned: asked.warned.map(([listed, warnings]) => listed.map((_rule, at) => {
      const wrong = rules.warningOf(listed, { warnings }, at);
      return wrong && `${wrong.word}: ${wrong.why}. ${wrong.mend}.`;
    })),
    renamed: rules.renamed(asked.commands, 'Lance', 'Spear'),
    commands: asked.commands.map((rule) => rules.sentence(vocabulary, rule)),
    statuses: asked.statuses.map((status) => rules.statusMark(status)),
    unknown: rules.sentence(vocabulary, {
      when: { id: 'always' }, do: { id: 'not-in-the-vocabulary' } }),
  };
  fs.rmSync(folder, { recursive: true, force: true });
  process.stdout.write(JSON.stringify(answer));
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
