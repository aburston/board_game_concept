// A program's listing, worked out as it is typed.
//
// The one compiler there is lives on the server, and it has the last word on
// whether a program is accepted. What this does is the half of that a person
// wants to see while typing: each line's tick cost from the tariff the server
// exports, each `:` definition's total on the line that opens it, and a mark
// on a line whose word the set does not have or that leaves a definition or
// a structure open, so a mistake is seen where it stands rather than reported
// afterwards.
//
// Pure, and reads nothing but its arguments, so it can be run outside a
// browser against the tariff and held to the server's own listing.

const NUMBER = /^-?\d+$/;
const CELL_MIN = -(2 ** 31);
const CELL_MAX = 2 ** 31 - 1;

/**
 * The words of a program's text as `{word, line}` pairs, comments gone.
 *
 * A `\` word runs a comment to the end of its line; a `(` word opens one
 * that `)` closes, on that line or a later one. Words are whatever
 * whitespace separates, exactly as `domain/program.py` reads them. The
 * `opened` of the answer is the line of a `(` comment never closed, or null.
 */
export function tokenise(text) {
  const lines = sourceLines(text);
  const tokens = [];
  let opened = null;
  lines.forEach((line, index) => {
    const number = index + 1;
    let at = 0;
    const end = line.length;
    while (at < end) {
      if (opened !== null) {
        const close = line.indexOf(')', at);
        if (close < 0) break;
        opened = null;
        at = close + 1;
        continue;
      }
      if (/\s/.test(line[at])) {
        at += 1;
        continue;
      }
      let stop = at;
      while (stop < end && !/\s/.test(line[stop])) stop += 1;
      const word = line.slice(at, stop);
      at = stop;
      if (word === '\\') break;
      if (word === '(') {
        opened = number;
        continue;
      }
      tokens.push({ word, line: number });
    }
  });
  return { tokens, opened };
}

/** The source as lines, numbered from one, as the server's `splitlines`
 * reads it: a text that ends in a newline has no line after it. */
function sourceLines(text) {
  const lines = String(text || '').split('\n');
  if (lines.length > 1 && lines[lines.length - 1] === '') lines.pop();
  return lines;
}

/**
 * The listing and the total of a straight run.
 *
 * `tariff` is what `/_/program` answers: `{ticks, constants, number, call,
 * memory_cells, ...}`. Without one - the server not yet asked - every line
 * costs nothing and nothing is marked; the server's check still runs.
 *
 * Each line comes back as `{line, text, ticks, definition, error}`: `ticks`
 * is the sum of the words on the line, a use of a defined word counting the
 * tick of its call, or null for a line with nothing to charge; `definition`
 * is `{name, ticks}` on the line a `:` opens a definition, with the total of
 * its body; `error` says what is wrong with the line, or is null. A word
 * the set does not have is marked and the rest of the program still priced;
 * a definition or structure that is misused stops the pricing where it
 * stands, as the server refuses the program there. `total` is what a
 * straight run through the top level costs, every use of a definition
 * priced at its total - which is not the sum of the lines, since a
 * definition is priced where it is written and spent where it is used.
 */
export function analyse(text, tariff) {
  const lines = sourceLines(text).map((raw, index) => ({
    line: index + 1, text: raw, ticks: null, definition: null, error: null,
  }));
  const ticks = (tariff && tariff.ticks) || null;
  if (!ticks) return { lines, total: 0 };
  const constants = (tariff && tariff.constants) || {};
  const numberTicks = tariff.number === undefined ? 1 : tariff.number;
  const callTicks = tariff.call === undefined ? 1 : tariff.call;
  const memoryCells = tariff.memory_cells || 1024;

  const { tokens, opened } = tokenise(text);
  const mark = (line, message) => {
    const entry = lines[line - 1];
    if (entry && entry.error === null) entry.error = message;
  };
  if (opened !== null) {
    mark(opened, 'a ( comment is never closed with )');
    return { lines, total: 0 };
  }

  // the items the words compile to, as the server charges them: each has
  // the line it came from and its cost, and a call names what it calls so a
  // definition's total can be followed
  const items = [];
  let main = [];                 // the top level's items, until placed
  let out = main;
  const words = new Map();       // name -> {kind: 'call'|'lit', total}
  const control = [];            // open if/else/begin/while frames
  let defining = null;           // {name, line, start} inside `: name`
  let allocated = 0;
  let position = 0;
  let stopped = false;

  const refuse = (line, message) => {
    mark(line, message);
    stopped = true;
  };
  const take = (line, what) => {
    if (position >= tokens.length) {
      refuse(line, `${what} needs a name after it`);
      return null;
    }
    return tokens[position++].word;
  };
  const newName = (token, line) => {
    const name = token.toLowerCase();
    if (name in ticks || name in constants) {
      refuse(line, `${token} is a word of the machine and cannot be redefined`);
      return null;
    }
    if (NUMBER.test(name)) {
      refuse(line, `${token} is a number, not a name`);
      return null;
    }
    if (words.has(name) || (defining && defining.name === name)) {
      refuse(line, `${token} is already defined`);
      return null;
    }
    return name;
  };
  const totalOf = (list) => list.reduce(
    (sum, item) => sum + item.cost + (item.call ? words.get(item.call).total : 0), 0);
  const close = (line, token, ...kinds) => {
    const top = control[control.length - 1];
    if (!top || !kinds.includes(top.kind)) {
      const opener = kinds.join(' or ');
      const article = 'aeiou'.includes(opener[0]) ? 'an' : 'a';
      refuse(line, `${token} without ${article} ${opener} to close`);
      return null;
    }
    return control.pop();
  };
  const emit = (line, cost, call) => {
    const item = { line, cost, call: call || null };
    out.push(item);
    items.push(item);
  };

  while (position < tokens.length && !stopped) {
    const { word: token, line } = tokens[position++];
    const word = token.toLowerCase();
    if (word === ':') {
      if (defining) {
        refuse(line, 'a definition cannot hold another: `:` before the last `;`');
      } else if (control.length) {
        const top = control[control.length - 1];
        refuse(line, `a definition cannot start inside ${top.word} on line ${top.line}`);
      } else {
        const taken = take(line, ':');
        const name = taken === null ? null : newName(taken, line);
        if (name !== null) {
          defining = { name, line, items: [] };
          out = defining.items;
        }
      }
    } else if (word === ';') {
      if (!defining) {
        refuse(line, '; without a : to end');
      } else if (control.length) {
        refuse(control[0].line, `${control[0].word} is never closed`);
      } else {
        emit(line, ticks[';']);
        const total = totalOf(defining.items);
        words.set(defining.name, { kind: 'call', total });
        const entry = lines[defining.line - 1];
        if (entry && entry.definition === null) {
          entry.definition = { name: defining.name, ticks: total };
        }
        defining = null;
        out = main;
      }
    } else if (word === 'constant' || word === 'variable' || word === 'create') {
      if (defining) {
        refuse(line, `${token} cannot be used inside a definition`);
      } else if (control.length) {
        refuse(line, `${token} cannot be used inside ${control[control.length - 1].word}`);
      } else if (word === 'constant') {
        const last = out[out.length - 1];
        if (!last || last.lit === undefined) {
          refuse(line, 'constant takes a number before it');
        } else {
          out.pop();
          items.splice(items.indexOf(last), 1);
          const taken = take(line, token);
          const name = taken === null ? null : newName(taken, line);
          if (name !== null) words.set(name, { kind: 'lit', total: 0 });
        }
      } else {
        const taken = take(line, token);
        const name = taken === null ? null : newName(taken, line);
        let cells = 1;
        if (name !== null && word === 'create') {
          const count = take(line, 'create name');
          if (count === null) continue;
          if (!NUMBER.test(count) || Number(count) < 1) {
            refuse(line, 'create takes a name, then a number of cells and allot');
            continue;
          }
          cells = Number(count);
          const allot = take(line, 'create name n');
          if (allot === null) continue;
          if (allot.toLowerCase() !== 'allot') {
            refuse(line, 'create takes a name, then a number of cells and allot');
            continue;
          }
        }
        if (name !== null) {
          if (allocated + cells > memoryCells) {
            refuse(line, `no memory left for ${token}: the ${memoryCells} cells are taken`);
          } else {
            words.set(name, { kind: 'lit', total: 0 });
            allocated += cells;
          }
        }
      }
    } else if (word === 'allot') {
      refuse(line, 'allot goes after create, a name and a number of cells');
    } else if (word === 'say') {
      if (position >= tokens.length) {
        refuse(line, 'say needs the name of a unit, or all, after it');
      } else {
        position += 1;
        emit(line, ticks.say);
      }
    } else if (word === 'if') {
      emit(line, ticks.if);
      control.push({ kind: 'if', line, word: token });
    } else if (word === 'else') {
      if (close(line, token, 'if') !== null) {
        emit(line, ticks.else);
        control.push({ kind: 'else', line, word: token });
      }
    } else if (word === 'then') {
      close(line, token, 'if', 'else');
    } else if (word === 'begin') {
      control.push({ kind: 'begin', line, word: token });
    } else if (word === 'until' || word === 'again') {
      if (close(line, token, 'begin') !== null) emit(line, ticks[word]);
    } else if (word === 'while') {
      const top = control[control.length - 1];
      if (!top || top.kind !== 'begin') {
        refuse(line, 'while without a begin to close');
      } else {
        emit(line, ticks.while);
        control.push({ kind: 'while', line, word: token });
      }
    } else if (word === 'repeat') {
      if (close(line, token, 'while') !== null
          && close(line, token, 'begin') !== null) {
        emit(line, ticks.repeat);
      }
    } else if (word in ticks) {
      emit(line, ticks[word]);
    } else if (word in constants) {
      emit(line, numberTicks);
      out[out.length - 1].lit = constants[word];
    } else if (NUMBER.test(word)) {
      const value = Number(word);
      if (value < CELL_MIN || value > CELL_MAX) {
        refuse(line, `${token} does not fit a cell (${CELL_MIN} to ${CELL_MAX})`);
      } else {
        emit(line, numberTicks);
        out[out.length - 1].lit = value;
      }
    } else if (words.has(word)) {
      const known = words.get(word);
      if (known.kind === 'call') {
        emit(line, callTicks, word);
      } else {
        emit(line, numberTicks);
        out[out.length - 1].lit = 0;
      }
    } else if (defining && word === defining.name) {
      refuse(line, `${token} cannot use itself`);
    } else {
      // a word the set does not have: marked, and the rest still priced,
      // so that two mistakes are seen at once
      mark(line, `${token} is not a word`);
    }
  }

  if (!stopped && defining) {
    mark(defining.line, `: ${defining.name} is never closed with ;`);
  } else if (!stopped && control.length) {
    mark(control[0].line, `${control[0].word} is never closed`);
  }

  for (const item of items) {
    const entry = lines[item.line - 1];
    if (entry) entry.ticks = (entry.ticks || 0) + item.cost;
  }
  return { lines, total: totalOf(main) };
}

/** Each source line with the ticks it costs; see `analyse`. */
export function listing(text, tariff) {
  return analyse(text, tariff).lines;
}

/** What a straight run of the program costs; see `analyse`. */
export function totalTicks(text, tariff) {
  return analyse(text, tariff).total;
}
