// Setup: designing unit types, writing their programs, and deploying units
// within a budget.
//
// The cost of a type is the sum of its four statistics, and it is shown as
// they are chosen rather than when the type is defined - the trade the budget
// exists to make is only a trade if you can see it while you are making it.
// A type's program is written here too, listed line by line with what each
// line costs in ticks, because the cost of thinking is the other half of
// that trade.
//
// The administrator's setup - sizing the board and registering players - is
// the same screen, because it is the same phase and the same commands.

import * as api from './api.js';
import { state, set, say, refuse, go, load, loadSeat, element, button,
         field, link } from './app.js';
import { play as playSound } from './sound.js';
import { renderBoard } from './board.js';
import { budgetBlock, budgetBlocks, namedSprite, statisticKey,
         statisticRows } from './blocks.js';
import { SPRITES, spritePicture } from './sprites.js';

export function renderArmoury() {
  const game = state.game;
  const wrap = element('div', {});
  if (!game) return element('p', { class: 'waiting' }, 'Loading');

  wrap.append(element('h1', {},
    `Game ${game.gameno} — `,
    game.number === 0 ? 'setting up' : `seat ${game.number}`));
  wrap.append(element('p', {}, link('← lobby', '#/lobby')));

  if (game.number === 0) {
    // the setup was committed: the board is published and the seats are
    // fixed, so this screen has nothing left to offer. It used to draw every
    // form anyway and refuse each one when it was used
    wrap.append(game.new_game === false
      ? renderCommittedAdminSetup(game)
      : renderAdminSetup(game));
    return wrap;
  }

  // this seat has committed its setup: its army is published, or has taken
  // the field, and nothing here can be changed either way. The screen used
  // to draw the designer and the deploy board anyway, over a board with
  // nothing of theirs on it, and refuse every command they gave it.
  //
  // Asked of the setup being closed rather than of orders being in flight:
  // orders stop being in flight the moment the turn resolves, and a seat
  // whose army was resolved - or refused, and left with nothing - was being
  // offered the forms again with every answer a refusal
  if (game.new_game === false || game.unprocessed_moves) {
    wrap.append(renderCommittedSetup(game));
    return wrap;
  }

  if (!game.board) {
    wrap.append(element('p', { class: 'card notice' },
      'The administrator has not sized the board yet. ' +
      'You can design types now and deploy once there is a board.'));
  }

  wrap.append(renderBudget(game));
  wrap.append(renderDesigner(game));
  wrap.append(renderTypes(game));
  wrap.append(renderProgramEditor(game));
  if (game.board) wrap.append(renderDeploy(game));
  if (game.board) wrap.append(renderDeployed(game));
  if (game.board) wrap.append(renderFlag(game));
  wrap.append(renderCommit(game));
  return wrap;
}

/**
 * What this seat has deployed, and a way to take any of it back.
 *
 * A deployment is a setup decision like every other one here, and every other
 * one can be taken back until it is committed. This one could not: a unit put
 * on the wrong square had to stay there, and a setup refused for clashing
 * with another player's square could not be fixed at all.
 */
function renderDeployed(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Deployed'));
  const mine = (game.units || []).filter(
    (unit) => unit.player === game.number);
  if (mine.length === 0) {
    card.append(element('p', { class: 'muted' },
      'Nothing deployed yet.'));
    return card;
  }
  const table = element('table', {});
  table.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Unit'), element('th', {}, 'Type'),
    element('th', { class: 'number' }, 'Square'),
    element('th', {}, ''))));
  const body = element('tbody', {});
  for (const unit of mine) {
    body.append(element('tr', {},
      element('td', {}, namedSprite(unit.sprite, unit.name)),
      element('td', {}, unit.type),
      element('td', { class: 'number' }, `(${unit.x}, ${unit.y})`),
      element('td', {}, button('take back', async () => {
        try {
          await api.perform(game.gameno, game.number,
                            api.removeUnit(unit.name));
          await loadSeat(game.gameno, game.number);
          say(`${unit.name} taken back.`);
        } catch (error) {
          refuse(error);
        }
        set({});
      }, { class: 'danger small' }))));
  }
  table.append(body);
  card.append(table);
  // and all of them at once. Taking an army back a unit at a time is a
  // decision per unit to unmake one decision, and a player who has laid out
  // a dozen units and changed their mind was asked for a dozen of them
  card.append(element('p', {},
    button(`Clear board (${mine.length} `
           + `${mine.length === 1 ? 'unit' : 'units'})`,
           () => clearBoard(game, mine), { class: 'danger' })));
  card.append(element('p', { class: 'small muted' },
    'Taking a unit back frees its square and its points, and is the same as '
    + 'never having deployed it. Once you commit, your units are published '
    + 'and this is no longer offered.'));
  return card;
}

/**
 * Take back every unit this seat has deployed, on one confirmation.
 *
 * There is no command for it and there does not need to be: it is the
 * `remove_unit` the list already sends, once per unit. The screen is redrawn
 * once at the end rather than after each one, so an army coming off the board
 * is one change rather than a dozen flickers.
 *
 * It stops at the first refusal. A refusal here means the setup is not what
 * this screen thinks it is - it has been committed from somewhere else, most
 * likely - and carrying on down the list would be a dozen more of the same
 * message.
 */
async function clearBoard(game, mine) {
  if (!mine.length) return;
  if (!window.confirm(
    `Take back all ${mine.length} of your deployed units? Their squares and `
    + 'their points come back, and nothing is left deployed.')) return;
  let taken = 0;
  let refusal = null;
  for (const unit of mine) {
    try {
      await api.perform(game.gameno, game.number, api.removeUnit(unit.name));
      taken += 1;
    } catch (error) {
      refusal = `${unit.name} could not be taken back: ${error.message}`;
      break;
    }
  }
  try {
    await loadSeat(game.gameno, game.number);
  } catch (error) {
    say(error.message);
  }
  (refusal ? refuse : say)(refusal
    || `${taken} ${taken === 1 ? 'unit' : 'units'} taken back. Your whole `
       + 'budget is yours to spend again.');
  set({});
}

/**
 * Which of this player's units carries their flag.
 *
 * Everybody can see where a flag is, and losing its carrier is losing the
 * game, so choosing which unit holds it is the last decision of a setup and
 * the one that cannot be taken back afterwards. A setup without one cannot
 * be committed, which this says before the button rather than after it.
 */
function renderFlag(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'The flag'));
  card.append(element('p', { class: 'small muted' },
    'One of your units carries your flag. Every player can see which square '
    + 'it is on — not what stands there — and if it is destroyed you are out '
    + 'of the game. It cannot be moved to another unit once you commit.'));

  const mine = (game.units || []).filter(
    (unit) => unit.player === game.number);
  if (mine.length === 0) {
    card.append(element('p', { class: 'notice small' },
      'Deploy a unit first: one of them has to carry it.'));
    return card;
  }

  const carrier = mine.find((unit) => unit.flag) || null;
  card.append(element('p', {},
    carrier
      ? element('span', {}, 'Carried by ',
                element('strong', {}, carrier.name),
                ` (${carrier.type}) at (${carrier.x}, ${carrier.y}).`)
      : element('span', { class: 'notice' },
                'Nothing carries it yet. Choose a unit below.')));

  const row = element('p', {});
  for (const unit of mine) {
    const holds = Boolean(unit.flag);
    row.append(button(holds ? `${unit.name} ✓` : unit.name, async () => {
      try {
        await api.perform(game.gameno, game.number, api.setFlag(unit.name));
        await loadSeat(game.gameno, game.number);
        say(`${unit.name} carries your flag.`);
      } catch (error) {
        refuse(error);
      }
      set({});
    }, { class: holds ? 'primary' : '' }), ' ');
  }
  card.append(row);
  return card;
}

/**
 * What a seat sees when it comes back to setup having already committed.
 *
 * Its army is waiting for the first turn to resolve, or has been through it,
 * and either way there is nothing to design and nothing to deploy. This says
 * which of the two it is, and sends the seat to the board, rather than
 * offering forms whose every answer is a refusal.
 */
function renderCommittedSetup(game) {
  const card = element('div', { class: 'card' });
  // waiting to be resolved, or resolved already: the second is not "waiting
  // to take the field" and saying so to somebody whose army is already on it
  // - or was refused, and is nowhere - reads as a screen that has not caught
  // up with the game
  const waiting = Boolean(game.unprocessed_moves);
  card.append(element('h2', {},
    waiting ? 'Your setup is committed' : 'Setup is over'));
  const deployed = (game.pending || []).filter(
    (entry) => entry.player === game.number);
  card.append(element('p', {},
    !waiting
      ? 'The game has been played. What happened to your army is in the '
        + 'replay.'
      : deployed.length
        ? `${deployed.length} `
          + `${deployed.length === 1 ? 'unit is' : 'units are'}`
          + ' waiting to take the field.'
        : 'You committed without deploying anything.'));
  if (deployed.length) {
    const list = element('ul', {});
    for (const entry of deployed) {
      list.append(element('li', {},
        `${entry.unit}${entry.type ? ` (${entry.type})` : ''} at `
        + `(${entry.x}, ${entry.y})`));
    }
    card.append(list);
  }
  card.append(element('p', { class: 'small muted' },
    waiting
      ? 'A committed setup cannot be withdrawn or amended. The game is '
        + 'played to its end the moment every player has committed one, '
        + 'and the replay is on the board then.'
      : 'A committed setup cannot be withdrawn or amended, and there is no '
        + 'second setup: the game was played out from it, and the replay '
        + 'is on the board.'));
  card.append(element('p', {},
    link('Go to the board',
         `#/play/${encodeURIComponent(game.gameno)}/${game.number}`,
         { class: 'primary-link' })));
  return card;
}

// --- the administrator's half

/**
 * What the administrator sees having committed a game's setup.
 *
 * Committing publishes the board and fixes the seats, and both are refused
 * afterwards, so there is nothing here to change. What there is to do is
 * watch, or wait for the people who hold the seats.
 */
function renderCommittedAdminSetup(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'This setup is committed'));
  card.append(element('p', {},
    game.board
      ? `The board is ${game.board.size_x}×${game.board.size_y} and `
      : 'The board is set and ',
    `${(game.players || []).length} `
    + `${(game.players || []).length === 1 ? 'seat is' : 'seats are'} `
    + 'registered. Neither can be changed now.'));

  const registered = game.players || [];
  if (registered.length) {
    const table = element('table', {});
    table.append(element('thead', {}, element('tr', {},
      element('th', { class: 'number' }, 'Seat'),
      element('th', { class: 'number' }, 'Budget'))));
    const body = element('tbody', {});
    for (const player of registered) {
      body.append(element('tr', {},
        element('td', { class: 'number' }, String(player.player)),
        element('td', { class: 'number' },
                player.budget === null ? '—' : String(player.budget))));
    }
    table.append(body);
    card.append(table);
  }

  card.append(element('p', { class: 'small muted' },
    'The game starts when every seat is held and every player has committed '
    + 'a setup of their own. Nothing is asked of you until then.'));
  card.append(element('p', {},
    link('Watch this game', `#/play/${encodeURIComponent(game.gameno)}/1000`),
    ' · ', link('back to the lobby', '#/lobby')));
  return card;
}

function renderAdminSetup(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'The board'));
  // sized as often as it takes, until this setup is committed. Everything
  // else in setup can be taken back, and a board that could not be was a
  // mistyped number you had to make a new game to correct.
  //
  // A size half-typed is held in `state`, because registering or removing a
  // seat redraws this screen and used to empty these two fields: the form
  // you were not using threw away the one you were. Nothing held means
  // whatever the board already is
  const bindSize = (label, key, sized) => {
    const made = field(label, 'number', undefined, { min: 2, max: 10 });
    made.input.value = state.boardSize[key] || sized;
    made.input.addEventListener('input', () => {
      state.boardSize[key] = made.input.value;
    });
    return made;
  };
  const x = bindSize('Width (2–10)', 'x', game.board ? game.board.size_x : '');
  const y = bindSize('Height (2–10)', 'y', game.board ? game.board.size_y : '');
  if (game.board) {
    card.append(element('p', { class: 'muted small' },
      `Sized ${game.board.size_x}×${game.board.size_y}. `
      + 'It can be changed until you commit this setup.'));
  }
  const sizing = element('form', { class: 'row' });
  sizing.append(element('div', { class: 'grow' }, x.label),
                element('div', { class: 'grow' }, y.label),
                element('p', {}, element('button',
                  { class: 'primary', type: 'submit' },
                  game.board ? 'Resize board' : 'Set board')));
  sizing.addEventListener('submit', send(game,
    () => api.setBoard(Number(x.input.value), Number(y.input.value)),
    // sent and accepted, so the fields go back to reading the board itself
    () => { state.boardSize = { x: '', y: '' }; }));
  card.append(sizing);

  card.append(element('h2', {}, 'Seats'));
  card.append(element('p', { class: 'small muted' },
    'A seat is a player number. Register them here; people take them from '
    + 'the lobby once this setup is committed. Seats can be added and '
    + 'removed until then, and neither after.'));

  const registered = game.players || [];
  if (registered.length) {
    const table = element('table', {});
    table.append(element('thead', {}, element('tr', {},
      element('th', { class: 'number' }, 'Seat'),
      element('th', { class: 'number' }, 'Budget'),
      element('th', {}, ''))));
    const body = element('tbody', {});
    for (const player of registered) {
      body.append(element('tr', {},
        element('td', { class: 'number' }, String(player.player)),
        element('td', { class: 'number' },
                player.budget === null ? '—' : String(player.budget)),
        // registering a seat is a decision like any other in setup, and
        // every other one can be taken back until it is committed
        element('td', {}, button('remove', async () => {
          if (!window.confirm(
            `Remove seat ${player.player} from this game?`)) return;
          try {
            await api.perform(game.gameno, 0,
                              api.removePlayer(player.player));
            await loadSeat(game.gameno, game.number);
            say(`Seat ${player.player} removed.`);
          } catch (error) {
            refuse(error);
          }
          set({});
        }, { class: 'danger small' }))));
    }
    table.append(body);
    card.append(table);
  }

  // the number a seat will have unless the administrator says otherwise:
  // the lowest one free. Registering four seats meant typing 1, 2, 3, 4 -
  // four numbers the screen already knew, and each one a chance to type 11
  // and register a seat nobody meant to have. A number typed over it is
  // kept in `state` like the board's size, so removing a seat no longer
  // empties the field being filled in beside it
  const number = field('Seat number (1–999)', 'number', undefined,
                      { min: 1, max: 999 });
  number.input.value = state.seatNumber || String(nextSeat(registered));
  number.input.addEventListener('input', () => {
    state.seatNumber = number.input.value;
  });
  const budget = field('Budget (leave blank for the default)', 'number',
                       undefined, { min: 1, max: 1000 });
  const form = element('form', { class: 'row' });
  form.append(element('div', { class: 'grow' }, number.label),
              element('div', { class: 'grow' }, budget.label),
              element('p', {}, element('button', { type: 'submit' },
                                       'Add seat')));
  form.addEventListener('submit', send(game, () => api.addPlayer(
    Number(number.input.value),
    budget.input.value === '' ? undefined : Number(budget.input.value)),
    // registered, so the field goes back to offering the next free number
    // rather than the one that has just been used
    () => { state.seatNumber = ''; }));
  card.append(form);

  card.append(element('h2', {}, 'Finish setup'));
  card.append(element('p', { class: 'small muted' },
    'Committing ends setup and publishes the board. Seats can still be ' +
    'taken until the first turn resolves.'));
  if (!game.board) {
    // said before the button rather than after it: a setup with no board
    // cannot be committed, and finding that out by pressing the button is
    // finding it out at the worst moment
    card.append(element('p', { class: 'notice small' },
      'Set the board first. A setup with no board cannot be committed.'));
  }
  card.append(button('Commit setup', async () => {
    try {
      await api.commit(game.gameno, 0);
      await load();
      say('Setup committed.');
    } catch (error) {
      refuse(error);
    }
  }, { class: 'primary', disabled: !game.board }));
  return card;
}

/**
 * The lowest seat number that is free, from 1 up.
 *
 * The lowest rather than one past the highest: a game whose seat 2 was
 * removed has a gap, and the next seat registered should fill it rather than
 * leaving the numbering with a hole in it for the rest of the game.
 *
 * 0 is the administrator's and 1000 the observer's, and neither is ever
 * offered: this counts from 1, and the field takes nothing above 999.
 */
function nextSeat(registered) {
  const taken = new Set((registered || []).map(
    (player) => Number(player.player)));
  let number = 1;
  while (taken.has(number) && number < 999) number += 1;
  return number;
}

// --- the player's half

function costOf(type) {
  return Number(type.attack) + Number(type.health) + Number(type.energy)
    + Number(type.compute || 0);
}

function me(game) {
  return (game.players || []).find(
    (player) => player.player === game.number) || {};
}

function renderBudget(game) {
  const mine = me(game);
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Budget'));
  if (mine.budget === null || mine.budget === undefined) {
    card.append(element('p', { class: 'muted' }, 'No budget to show.'));
    return card;
  }
  const spent = Number(mine.spent || 0);
  const left = Number(mine.left);
  const worth = budgetBlock(mine.budget);
  // the blocks are what is left, and the figures are what is exact: a block
  // is lit only while all of its points are there to spend
  card.append(budgetBlocks(mine.budget, left));
  card.append(element('p', { class: 'small' },
    element('strong', {}, `${left} left`),
    ` of ${mine.budget} — ${spent} spent. A block is worth ${worth} `
    + `${worth === 1 ? 'point' : 'points'}.`));
  return card;
}

function renderDesigner(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Design a type'));

  // every input reads its value from `state.design` and writes back on the
  // way through, so a redraw - a refusal, a reload of the views - finds the
  // design where it left it
  const bind = (label, type, key, limits) => {
    const made = field(label, type, undefined, limits);
    made.input.value = state.design[key];
    made.input.addEventListener('input', () => {
      state.design[key] = made.input.value;
    });
    return made;
  };
  const name = bind('Name', 'text', 'name');
  const symbol = bind('Symbol (one character)', 'text', 'symbol');
  // the ranges are the domain's - attack 0 to 10, health 1 to 10, energy 0
  // to 100 - said here so the field refuses what the server would, rather
  // than letting a negative through to be told off for it
  const attack = bind('Attack (0–10)', 'number', 'attack',
                      { min: 0, max: 10 });
  const health = bind('Health (1–10)', 'number', 'health',
                      { min: 1, max: 10 });
  const energy = bind('Energy (0–100)', 'number', 'energy',
                      { min: 0, max: 100 });
  // compute is the fourth statistic: what the type's controller has. 0 is a
  // type with no controller - a wall, a turret - which runs no program and
  // is exempt from needing the energy to move
  const compute = bind('Compute (0–10)', 'number', 'compute',
                       { min: 0, max: 10 });

  const cost = element('strong', {}, '3');
  const price = element('p', { class: 'small' }, 'Costs ', cost, ' points — ',
    element('span', { class: 'muted' },
            'attack + health + energy + compute'));
  const thinking = element('p', { class: 'small muted' });

  // the cost moves as the design is chosen: this is what makes the trade
  // visible while it is being made rather than after it is refused
  const recost = () => {
    const total = Number(attack.input.value || 0)
      + Number(health.input.value || 0) + Number(energy.input.value || 0)
      + Number(compute.input.value || 0);
    cost.textContent = String(total);
    const left = Number(me(game).left);
    price.classList.toggle('unaffordable',
                           Number.isFinite(left) && total > left);
    const brain = Number(compute.input.value || 0);
    const perCompute = (state.costs && state.costs.ticks_per_compute) || 100;
    thinking.textContent = brain > 0
      ? `With compute ${brain} its controller may think ${brain * perCompute} `
        + `ticks a turn, and ${brain * perCompute} ticks of thinking cost it `
        + 'one energy.'
      : 'With compute 0 it has no controller: it runs no program, holds its '
        + 'square and strikes back when struck.';
  };
  for (const stat of [attack, health, energy, compute]) {
    stat.input.addEventListener('input', recost);
  }

  const form = element('form', {});
  form.append(element('div', { class: 'row' },
    element('div', { class: 'grow' }, name.label),
    element('div', { class: 'grow' }, symbol.label)));
  form.append(element('div', { class: 'row' },
    element('div', { class: 'grow' }, attack.label),
    element('div', { class: 'grow' }, health.label),
    element('div', { class: 'grow' }, energy.label),
    element('div', { class: 'grow' }, compute.label)));
  form.append(renderSpritePicker());
  form.append(price);
  form.append(thinking);
  form.append(element('p', { class: 'small muted' },
    'A type that thinks must have at least the energy to move once. One '
    + 'with no compute need not: it holds a square and strikes what walks '
    + 'into it.'));
  form.append(element('p', {},
    element('button', { class: 'primary', type: 'submit' }, 'Define type')));
  form.addEventListener('submit', send(game, () => api.addType(
    name.input.value.trim(), symbol.input.value.trim(),
    Number(attack.input.value), Number(health.input.value),
    Number(energy.input.value), Number(compute.input.value || 0),
    state.design.sprite), () => {
      // only once it was accepted: a refusal leaves the design to be fixed
      state.design = { name: '', symbol: '', attack: '1', health: '1',
                       energy: '1', compute: '0', sprite: '' };
    }));
  card.append(form);
  recost();
  return card;
}

/**
 * The sprites, to pick one from for the type being designed.
 *
 * Radio buttons drawn as pictures, so the keyboard moves among them as it
 * does among any others and each is read out by its name. None is a choice
 * too: a type that names no sprite is given one by the server.
 */
function renderSpritePicker() {
  const picker = element('fieldset', { class: 'sprite-picker' });
  const picked = element('strong', {});
  const say_ = () => {
    picked.textContent = state.design.sprite || 'chosen for you';
  };
  picker.append(element('legend', {}, 'Sprite: ', picked));
  for (const name of ['', ...Object.keys(SPRITES)]) {
    const input = element('input', {
      type: 'radio', name: 'sprite', value: name,
      'aria-label': name || 'chosen for you',
    });
    input.checked = state.design.sprite === name;
    input.addEventListener('change', () => {
      state.design.sprite = name;
      say_();
    });
    picker.append(element('label', { title: name || 'chosen for you' }, input,
      element('span', { class: 'tile' },
              name ? spritePicture(name) : element('span', {}, 'any'))));
  }
  say_();
  return picker;
}

function renderTypes(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Your types'));
  const mine = (game.types || []).filter(
    (type) => type.player === game.number);
  if (mine.length === 0) {
    card.append(element('p', { class: 'muted' },
      'None yet. Defining a type is free; deploying is what spends.'));
    return card;
  }
  const left = Number(me(game).left);
  card.append(statisticKey(true));
  const table = element('table', {});
  table.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Type'), element('th', {}, 'Statistics'),
    element('th', {}, 'Program'),
    element('th', { class: 'number' }, 'Cost'),
    element('th', {}, ''))));
  const body = element('tbody', {});
  for (const type of mine) {
    const cost = costOf(type);
    const affordable = !Number.isFinite(left) || cost <= left;
    const brain = Number(type.compute || 0);
    body.append(element('tr', {},
      element('td', {}, namedSprite(type.sprite,
        element('strong', {}, type.name),
        element('div', { class: 'small muted' }, `symbol ${type.symbol}`))),
      element('td', {}, statisticRows({ ...type, compute: brain })),
      // whether it carries a program; the program itself is in the editor
      // below. A type with no compute has no controller and is said so,
      // rather than being shown as a type that forgot its program
      element('td', { class: 'small' }, brain === 0
        ? element('span', { class: 'muted' }, 'no controller')
        : (type.program
          ? button('edit', () => set({ program: { type: type.name,
                                                  text: null } }),
                   { class: 'small link' })
          : button('write one', () => set({ program: { type: type.name,
                                                       text: '' } }),
                   { class: 'small' }))),
      element('td', { class: 'number' }, String(cost)),
      element('td', {}, affordable
        ? element('span', { class: 'tag good' }, 'affordable')
        : element('span', { class: 'tag warn' }, 'too dear'))));
  }
  table.append(body);
  card.append(table);
  return card;
}

/**
 * A type's program, written or pasted, with every line's tick cost beside it.
 *
 * The program is C, and the server's compiler is the one lister there is:
 * the text is sent to the check a moment after typing pauses, and what comes
 * back is drawn beside it - each line's ticks, a function's total under the
 * line that opens it, the straight run, and a line the compiler refuses
 * marked with its message. While a new answer is on its way the last listing
 * stays, marked as being refreshed. Beneath the listing fold the cost table,
 * which says what each operation and function of the language costs, and
 * the machine code the program compiled to, for whoever wants to see what
 * the units run. The program is not sent until the compiler accepts it.
 *
 * What is being edited lives in `state.program`: the type, and the text as
 * it stands. A redraw - a refusal, a reload of the views - finds it there.
 * `text: null` means the stored program has not been read into the editor
 * yet, and is read once. `state.programCheck` is the server's last answer,
 * with the text it was for.
 */
function renderProgramEditor(game) {
  const card = element('div', { class: 'card program-editor' });
  card.append(element('h2', {}, 'Program'));
  const thinkers = (game.types || []).filter(
    (type) => type.player === game.number && Number(type.compute || 0) > 0);
  if (thinkers.length === 0) {
    card.append(element('p', { class: 'muted' },
      'None of your types has compute, so none has a controller to program. '
      + 'A type with compute 0 holds its square and strikes back when '
      + 'struck.'));
    return card;
  }

  const editing = state.program || { type: '', text: '' };
  const chooser = element('select', { id: 'program-type' });
  for (const type of thinkers) {
    chooser.append(element('option', { value: type.name },
      `${type.name} — compute ${type.compute}`
      + (type.program ? '' : ' — no program yet')));
  }
  const chosen = thinkers.find((type) => type.name === editing.type)
    || thinkers[0];
  chooser.value = chosen.name;
  chooser.addEventListener('change', () => {
    set({ program: { type: chooser.value, text: null } });
  });

  // the stored program is read once into the editor, when a type is chosen
  // whose text is not in hand yet
  if (editing.type !== chosen.name || editing.text === null) {
    state.program = { type: chosen.name, text: '' };
    if (chosen.program) {
      api.readProgram(game.gameno, game.number, chosen.name)
        .then((answer) => {
          if (state.program && state.program.type === chosen.name) {
            set({ program: { type: chosen.name,
                             text: (answer.program || {}).program || '' } });
          }
        })
        .catch((error) => say(error.message));
    }
  }
  const text = state.program.text || '';
  const costs = state.costs || null;
  const perCompute = (costs && costs.ticks_per_compute) || 100;
  const compute = Number(chosen.compute);
  const cap = compute * perCompute;

  card.append(element('label', { for: 'program-type' }, 'Type', chooser));
  card.append(element('p', { class: 'small muted' },
    `${chosen.name} has compute ${compute}: its controller may think `
    + `${cap} ticks a turn, and ${cap} ticks cost it one energy. A controller `
    + 'that reaches the cap gives no order that turn.'));

  const editor = element('textarea', {
    id: 'program-text', rows: Math.max(8, text.split('\n').length + 1),
    spellcheck: 'false', 'aria-label': `program of ${chosen.name}`,
  });
  editor.value = text;
  // the server's last answer is current when it was for this text; until
  // the next arrives, the last listing is kept and marked as being refreshed
  const check = state.programCheck || null;
  const current = check !== null && check.text === text;
  const stale = check !== null && !current;
  if (text.trim() && !current && renderProgramEditor._asked !== text) {
    // the check is asked for a moment after typing pauses, once per text
    renderProgramEditor._asked = text;
    window.clearTimeout(renderProgramEditor._timer);
    renderProgramEditor._timer = window.setTimeout(async () => {
      const typed = text;
      try {
        const answer = await api.checkProgram(typed, compute);
        if (state.program && state.program.text === typed) {
          set({ programCheck: { text: typed, ...answer } });
        }
      } catch (error) {
        // a check that could not be made is not a refusal
      }
    }, 400);
  }
  const lines = check ? check.lines : [];
  const total = check && check.ok === true ? check.total : 0;
  editor.addEventListener('input', () => {
    state.program = { type: chosen.name, text: editor.value };
    // the whole screen is redrawn, which asks the server about the new text
    // a moment later; the editor keeps the caret where it was by being given
    // focus and its position back
    set({});
    const again = document.getElementById('program-text');
    if (again) {
      again.focus();
      again.setSelectionRange(editor.selectionStart, editor.selectionEnd);
    }
  });

  const table = element('table', { class: stale ? 'listing stale' : 'listing' });
  table.append(element('thead', {}, element('tr', {},
    element('th', { class: 'number' }, 'Line'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, stale ? 'Program (refreshing)' : 'Program'))));
  const body = element('tbody', {});
  for (const line of lines) {
    const wrong = line.error;
    body.append(element('tr', { class: wrong ? 'bad' : '' },
      element('td', { class: 'number' }, String(line.line)),
      element('td', { class: 'number' },
              line.ticks === null || line.ticks === undefined
                ? '' : String(line.ticks)),
      element('td', {}, element('code', {}, line.text || ' '),
              wrong ? element('span', { class: 'tag warn' }, wrong) : null)));
    // what the function a line opens costs, as a whole, beneath it: the
    // price of every call of it, beyond the tick of the call
    if (line.function) {
      body.append(element('tr', { class: 'function' },
        element('td', {}),
        element('td', { class: 'number' }, String(line.function.ticks)),
        element('td', {}, element('code', {}, `${line.function.name}()`),
                ' as a whole, each time it is called')));
    }
  }
  table.append(body);

  card.append(element('div', { class: 'row' },
    element('div', { class: 'grow' }, editor),
    element('div', { class: 'grow' }, table)));
  if (check && check.ok === false && current) {
    card.append(element('p', { class: 'small' },
      element('span', { class: 'tag warn' }, 'refused'),
      ` line ${check.line}: ${check.message}`));
  } else {
    card.append(element('p', { class: 'small' },
      element('strong', {}, `${total} ticks`), ' for a straight run — ',
      `${cap} is the most a turn may think, and ${cap} ticks cost one energy`,
      total > cap
        ? element('span', { class: 'tag warn' }, 'over the cap')
        : null));
  }
  // the cost table and the machine code, folded: the one for a player who
  // wants to know what a line will cost, the other for one who wants to see
  // what the units run
  card.append(renderCostTable(costs));
  card.append(renderMachineCode(current && check.ok === true
                                ? check.machine : null));
  const accepted = !text.trim() || (current && check.ok === true);
  card.append(element('p', {},
    button('Set program', async () => {
      try {
        await api.perform(game.gameno, game.number,
                          api.setProgram(chosen.name, state.program.text));
        await loadSeat(game.gameno, game.number);
        say(`${chosen.name} carries this program.`);
      } catch (error) {
        refuse(error);
        const found = /line (\d+): (.*)$/.exec(error.message);
        if (found) {
          state.programCheck = {
            text: state.program.text, ok: false,
            line: Number(found[1]), message: found[2],
            lines: state.program.text.split('\n').map((raw, index) => ({
              line: index + 1, text: raw, ticks: null, function: null,
              error: index + 1 === Number(found[1]) ? found[2] : null,
            })),
          };
        }
      }
      set({});
    }, { class: 'primary', disabled: !accepted }),
    accepted ? null
      : element('span', { class: 'small muted' },
                current
                  ? ' Fix the marked line first: a program is not sent until '
                    + 'the compiler accepts it.'
                  : ' Checking the program.')));
  return card;
}

/**
 * The cost table, folded beneath the editor: what each operation of the
 * language and each function of unit.h costs, each shown on a line of C
 * with what that whole line costs, then the ticks a point of compute buys
 * and the machine's limits. Nothing here is typed in by hand: the server
 * builds it by compiling each row's line, so the two cannot disagree.
 */
function renderCostTable(costs) {
  if (!costs || !costs.operations) return null;
  const panel = element('details', { class: 'cost-table' },
    element('summary', {}, 'What each operation and function costs'));
  const operations = element('table', { class: 'costs' });
  operations.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Operation'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, 'For example'),
    element('th', { class: 'number' }, 'The line'))));
  let body = element('tbody', {});
  for (const row of costs.operations) {
    body.append(element('tr', {},
      element('td', {}, row.what),
      element('td', { class: 'number' }, String(row.ticks)),
      element('td', {}, element('code', {}, row.example),
              element('div', { class: 'small muted' }, row.note)),
      element('td', { class: 'number' }, String(row.line_ticks))));
  }
  operations.append(body);
  panel.append(operations);
  const functions = element('table', { class: 'costs' });
  functions.append(element('thead', {}, element('tr', {},
    element('th', {}, 'Function of unit.h'),
    element('th', { class: 'number' }, 'Ticks'),
    element('th', {}, 'What it does'),
    element('th', { class: 'number' }, 'A call'))));
  body = element('tbody', {});
  for (const row of costs.builtins) {
    body.append(element('tr', {},
      element('td', {}, element('code', {}, row.prototype)),
      element('td', { class: 'number' }, String(row.ticks)),
      element('td', {}, row.note,
              element('div', { class: 'small muted' },
                      element('code', {}, row.example))),
      element('td', { class: 'number' }, String(row.line_ticks))));
  }
  functions.append(body);
  panel.append(functions);
  panel.append(element('p', { class: 'small' },
    `A point of compute buys ${costs.ticks_per_compute} ticks a turn, and `
    + `${costs.ticks_per_compute} ticks cost one energy. Every int, bool, `
    + `struct field and array element is one ${costs.cell_bits}-bit cell `
    + `that wraps; a program may use ${costs.memory_cells} cells, which keep `
    + 'their values between turns. An expression may hold '
    + `${costs.data_depth} values at once and calls may nest `
    + `${costs.call_depth} deep. sleep takes 1 to ${costs.max_sleep} turns.`));
  return panel;
}

/**
 * The machine code the program compiled to, folded beneath the editor:
 * what the units run, with each line of C as a comment above the words it
 * became. Shown only to whoever opens it.
 */
function renderMachineCode(machine) {
  const panel = element('details', { class: 'machine-code' },
    element('summary', {}, 'The machine code'));
  panel.append(machine
    ? element('pre', { class: 'machine' }, machine)
    : element('p', { class: 'small muted' },
              'The machine code appears once the program compiles.'));
  return panel;
}

function renderDeploy(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Deploy'));
  const mine = (game.types || []).filter(
    (type) => type.player === game.number);
  if (mine.length === 0) {
    card.append(element('p', { class: 'muted' },
      'Design a type first.'));
    return card;
  }

  const chooser = element('select', {});
  for (const type of mine) {
    chooser.append(element('option', { value: type.name },
                           `${type.name} — ${costOf(type)} points`));
  }
  // deploying redraws this whole screen, and a chooser built from nothing
  // comes back on its first option - so laying down five of one type meant
  // choosing it five times. Kept in `state` like everything else half-done
  // here, and dropped back to the first type if that one is gone
  if (mine.some((type) => type.name === state.deployType)) {
    chooser.value = state.deployType;
  } else {
    state.deployType = chooser.value;
  }
  chooser.addEventListener('change', () => {
    state.deployType = chooser.value;
  });
  const unitName = field('Unit name', 'text');
  unitName.input.value = state.unitName;
  unitName.input.addEventListener('input', () => {
    state.unitName = unitName.input.value;
  });
  card.append(element('div', { class: 'row' },
    element('div', { class: 'grow' }, element('label', {}, 'Type', chooser)),
    element('div', { class: 'grow' }, unitName.label)));
  // the rows this seat may deploy in, as the server publishes them. The rest
  // of the board is greyed and takes no click: a limit that only refuses
  // after the fact is one you learn by being told off
  const area = game.placement;
  const placeable = area && area.restricted ? area.rows : null;
  card.append(element('p', { class: 'small muted' },
    'Then choose a square on the board. Clicking a unit you have already '
    + 'placed takes it back, and its points with it.'));
  if (placeable) {
    const neutral = area.neutral_row;
    card.append(element('p', { class: 'small muted' },
      'You deploy in your own half of the board — the greyed squares are '
      + (neutral === null || neutral === undefined
        ? 'the other player\'s.'
        : 'the other player\'s, and the middle row, which is neutral.')));
  }

  // a unit this seat has already placed is a unit to take back rather than a
  // square to deploy on. Deploying there is refused anyway - the square is
  // held - so the click had nothing else it could mean, and hunting the name
  // down in the list below to undo a misplaced unit was work the board could
  // do for you.
  //
  // It has to be `onUnit` and not the square underneath: a unit draws an
  // invisible target across its whole square, so a click on a deployed unit
  // lands on the unit and never reaches the square below it
  const takeBack = async (unit) => {
    try {
      await api.perform(game.gameno, game.number, api.removeUnit(unit.name));
      await loadSeat(game.gameno, game.number);
      playSound('lift');
      say(`${unit.name} taken back from (${unit.x}, ${unit.y}).`);
    } catch (error) {
      refuse(error);
    }
  };

  /**
   * Move a deployed unit to another square, by dragging it there.
   *
   * There is no command for moving one: it is the two decisions a player
   * would otherwise make by hand, taking it back and putting it down again.
   * The two are not one call, so the square is checked here first - which
   * settles the ordinary refusals without asking - and the unit is put back
   * where it came from if the server refuses the placement anyway.
   *
   * Taking a unit back takes its flag with it, so a carrier that has been
   * moved is designated again.
   */
  const replace = async (unit, x, y) => {
    if (x < 0 || y < 0 || x >= game.board.size_x || y >= game.board.size_y) {
      return;
    }
    if (placeable && !placeable.includes(y)) {
      refuse(`You may not deploy in row ${y}.`);
      return;
    }
    if (x === unit.x && y === unit.y) return;
    const held = (game.units || []).find(
      (each) => each.x === x && each.y === y);
    if (held) {
      refuse(`${held.name} is already on (${x}, ${y}).`);
      return;
    }
    try {
      await api.perform(game.gameno, game.number, api.removeUnit(unit.name));
    } catch (error) {
      refuse(error);
      return;
    }
    try {
      await api.perform(game.gameno, game.number,
                        api.addUnit(unit.type, unit.name, x, y));
      if (unit.flag) {
        await api.perform(game.gameno, game.number, api.setFlag(unit.name));
      }
      playSound('drop');
      say(`${unit.name} moved to (${x}, ${y}).`);
    } catch (error) {
      try {
        await api.perform(game.gameno, game.number,
                          api.addUnit(unit.type, unit.name, unit.x, unit.y));
        if (unit.flag) {
          await api.perform(game.gameno, game.number, api.setFlag(unit.name));
        }
        refuse(error);
      } catch (lost) {
        // both refused: the unit is off the board and saying nothing would
        // leave the player to notice a missing unit for themselves
        refuse(`${unit.name} could not be moved to (${x}, ${y}) — `
          + `${error.message} — and is no longer deployed: ${lost.message}`);
      }
    }
    await loadSeat(game.gameno, game.number);
    set({});
  };

  card.append(renderBoard(game.board, game.units, {
    mine: game.number,
    placeable,
    onUnit: takeBack,
    onDrop: replace,
    onSquare: async (x, y) => {
      // an enemy unit is never on this board during setup, but a square that
      // somehow holds one of this seat's units takes the same route as a
      // click on the unit itself, so the two cannot come apart
      const standing = (game.units || []).find(
        (unit) => unit.player === game.number && unit.x === x && unit.y === y);
      if (standing) {
        await takeBack(standing);
        return;
      }
      const name = unitName.input.value.trim()
        || `${chooser.value}-${(game.units || []).length + 1}`;
      try {
        await api.perform(game.gameno, game.number,
                          api.addUnit(chooser.value, name, x, y));
        state.unitName = '';
        await loadSeat(game.gameno, game.number);
        playSound('drop');
        say(`${name} deployed at (${x}, ${y}).`);
      } catch (error) {
        refuse(error);
      }
    },
  }));
  return card;
}

function renderCommit(game) {
  const card = element('div', { class: 'card' });
  card.append(element('h2', {}, 'Commit'));
  card.append(element('p', { class: 'small muted' },
    'Committing publishes your army, types, programs and flag. It cannot be '
    + 'withdrawn or amended, and the game is played out from it the moment '
    + 'the last setup is committed: every turn, by the controllers, with no '
    + 'orders from anybody.'));
  // a setup with nothing carrying the flag is refused by the server, and
  // finding that out by pressing the button is finding it out at the worst
  // moment
  const carrier = (game.units || []).some(
    (unit) => unit.player === game.number && unit.flag);
  if (!carrier) {
    card.append(element('p', { class: 'notice small' },
      'One of your units must carry your flag before you can commit.'));
  }
  card.append(button('Commit setup', async () => {
    if (!window.confirm(
      'Commit? This cannot be withdrawn or amended, and the game plays out '
      + 'from it.')) return;
    try {
      await api.commit(game.gameno, game.number);
      go(`#/play/${encodeURIComponent(game.gameno)}/${game.number}`);
      await load();
    } catch (error) {
      refuse(error);
    }
  }, { class: 'primary', disabled: !carrier }));
  return card;
}

// --- one shape for every form that sends a command

function send(game, build, accepted) {
  return async (event) => {
    event.preventDefault();
    try {
      await api.perform(game.gameno, game.number, build());
      if (accepted) accepted();
      await loadSeat(game.gameno, game.number);
      say(null);
    } catch (error) {
      refuse(error);
    }
    // the whole screen is redrawn from state, never patched in place
    set({});
  };
}
