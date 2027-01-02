// The levels of the campaign and an army known to win each, in the order they
// can be won in: Basics is fought with what it gives, arranged as it asks, and
// the others with an army that is made.

const { hacker, proofs, ways } = require('./walks/levels.json');

const basics = ways.map((way) => {
  const units = new Map(way.opens.map((unit) => [unit.name, unit]));
  for (const { unit, to } of way.moves) units.set(unit.name, to);
  for (const { name } of way.back) units.delete(name);
  for (const unit of way.added) units.set(unit.name, unit);
  // a level that says nothing of the flag leaves it where it is
  return { key: way.key, given: true, units: [...units.values()],
           flag: way.flag ? way.flag.name : null };
});

const ladder = ['', 'command-', 'freeplay-'].flatMap((chapter) => Object.values(proofs)
  .filter(({ step, number }) => step === `${chapter}${number}`)
  .sort((a, b) => a.number - b.number)
  .map((proof) => ({ key: proof.step, given: false, units: proof.units,
    flag: proof.flag.name,
    types: proof.types.map((type) => ({ symbol: type.name[0], ...type })) })));

module.exports = { basics, hacker, ladder };
