"""Programs made up from a seed, for two compilers to be compared on.

`valid` makes programs of the language's every construct, most of which
compile; `broken` spoils one; `directives` makes text for the preprocessor
alone; `mistaken` uses what a program has in the wrong places. The same seed gives the same program.
"""

import random
import re

DIRECTIONS = ('NORTH', 'EAST', 'SOUTH', 'WEST')
SENSORS = ('health()', 'energy()', 'me()', 'turn()', 'pos().x', 'pos().y',
           'my_flag().y', 'enemy_flag().x', 'contact().health', 'extent().w',
           'nearest_enemy().d', 'map(1, 2).kind', 'recv().a')
BINARY = ('+', '-', '*', '/', '%', '&', '|', '^', '==', '!=', '<', '>', '<=',
          '>=', '&&', '||')
ASSIGN = ('=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=')
ODD = ('\u00a0', '\u00e9', '\u2028', '\U0001f409', '\x0b', '\x0c', '\x85',
       '\x1c', '\0', '\t', '\\', '\\\n', '"', "'", "'a'", "'\\n'", "'\u00e9'",
       '/*', '*/', '//', '#', '##', '$', '@', '`', '...', '->', '\r', '0x',
       '0b1', '1.5', '1e3', '10u', '2147483647', '2147483648', '-2147483648',
       '9223372036854775807', '9223372036854775808', '9' * 40, '0x7fffffff',
       '0xffffffff', '017', '__LINE__', 'NULL', 'int', 'return', 'goto',
       'float', 'sizeof', '{', '}', '(', ')', ';', ',', '?', ':', '[', ']')
LINES = ('#if 1', '#endif', '#else', '#elif 0', '#define A A', '#undef NEED',
         '#define NEED 4', '#include <math.h>', '#include "unit.h"',
         '#error stop', '#pragma once', '#forth', '#', '#define F(a,a) a',
         '#if (1 << 62) * 4', '#if 1 / 0', '#line 4', '#include <stdint.h>')


class _Maker:
    def __init__(self, seed):
        self.random = random.Random(f'program {seed}')
        self.ints = ['seen', 'count', 'NEED']
        self.written = ['seen', 'count']
        self.functions = []
        self.names = 0
        self.loops = 0

    def name(self):
        self.names += 1
        # some of them names the machine has for itself
        return self.random.choice(('a', 'way', 'dup', 'Seen', 'x_')) + str(
            self.names) if self.random.random() < .9 else f'over{self.names}'

    def value(self, depth=2):
        """An expression that is a number."""
        draw = self.random
        if depth == 0 or draw.random() < .3:
            return draw.choice((
                str(draw.choice((0, 1, 2, 3, 7, 100, 2147483647))),
                hex(draw.randrange(256)), draw.choice(self.ints),
                draw.choice(SENSORS), f'row[{draw.randrange(4)}]',
                'here.x', 'at->y', '*cell', "'a'", 'true'))
        lower = depth - 1
        kind = draw.randrange(9)
        if kind < 4:
            return (f'({self.value(lower)} {draw.choice(BINARY)} '
                    f'{self.value(lower)})')
        if kind == 4:
            return f'{draw.choice("-~!")}{self.value(lower)}'
        if kind == 5:
            return (f'({self.value(lower)} ? {self.value(lower)} : '
                    f'{self.value(lower)})')
        if kind == 6:
            return f'({self.value(lower)} {draw.choice(("<<", ">>"))} {draw.randrange(5)})'
        if kind == 7:
            return (f'{draw.choice(("min", "max", "dist"))}'
                    f'({self.value(lower)}, {self.value(lower)})')
        if self.functions:
            name, takes = draw.choice(self.functions)
            return f'{name}({", ".join(self.value(0) for _ in range(takes))})'
        return f'row[{draw.choice(("seen", "count", "1", "here.x", "4"))}]'

    def place(self):
        """Something that can be assigned to."""
        return self.random.choice((*self.written, 'row[2]', 'row[count]',
                                   'here.y', 'at->x', '*cell', 'grid[1].x'))

    def block(self, depth, indent):
        held = list(self.ints), list(self.written)
        lines = [line for _ in range(self.random.randint(1, 3))
                 for line in self.statement(depth, indent)]
        self.ints, self.written = held
        return lines

    def statement(self, depth, indent):
        draw, pad = self.random, '    ' * indent
        kind = draw.randrange(14 if depth else 8)
        if kind < 3:
            return [f'{pad}{self.place()} {draw.choice(ASSIGN)} {self.value()};']
        if kind == 3:
            name, value = self.name(), self.value()
            self.ints.append(name)
            self.written.append(name)
            return [f'{pad}int {name} = {value};']
        if kind == 4:
            return [f'{pad}{draw.choice(self.written)}'
                    f'{draw.choice(("++", "--"))};']
        if kind == 5:
            change = draw.choice((
                'here = pos()', 'at = &here', 'cell = &row[1]', 'cell = &seen',
                'grid[0] = grid[1]'))
            return [f'{pad}{change};']
        if kind == 6:
            return [pad + draw.choice((
                f'move({draw.choice(DIRECTIONS)});', 'hold();', 'flush();',
                f'say("all", {self.value(0)}, 2, NEED);', 'STEP(SOUTH);',
                'sleep(2);', 'say("keep1", 1, 2, 3);'))]
        if kind == 7:
            if self.loops and draw.random() < .6:
                return [pad + draw.choice(('break;', 'continue;'))]
            return [f'{pad};']
        body = lambda: self.block(depth - 1, indent + 1)  # noqa: E731
        if kind < 11:
            lines = [f'{pad}if ({self.value()}) {{', *body()]
            if draw.random() < .5:
                lines += [f'{pad}}} else {{', *body()]
            return [*lines, f'{pad}}}']
        if kind == 11:
            lines = [f'{pad}switch ({self.value(1)}) {{']
            for case in range(draw.randint(1, 3)):
                lines += [f'{pad}case {case}:', *body()]
                if draw.random() < .8:
                    lines.append(f'{pad}    break;')
            if draw.random() < .6:
                lines += [f'{pad}default:', *body()]
            return [*lines, f'{pad}}}']
        self.loops += 1
        inside = body()
        self.loops -= 1
        return draw.choice((
            [f'{pad}while ({self.value(1)}) {{', *inside, f'{pad}}}'],
            [f'{pad}do {{', *inside, f'{pad}}} while ({self.value(1)});'],
            [f'{pad}for (int i = 0; i < 4; i++) {{', *inside, f'{pad}}}']))

    def program(self):
        draw = self.random
        lines = ['#include <unit.h>', f'#define NEED {draw.randrange(9)}',
                 '#define STEP(d) do { move(d); halt(); } while (0)',
                 'struct spot { int x; int y; };', 'int seen;',
                 f'static int count = {draw.randrange(50)};',
                 'int row[4] = {1, 2, 3};', 'struct point here;',
                 'struct point *at;', 'struct spot grid[2];', 'int *cell;']
        if draw.random() < .4:
            lines += [f'#if NEED {draw.choice(("<", ">", "=="))} 4 && 1',
                      'const int LIMIT = 9;', '#else',
                      'const int LIMIT = -2;', '#endif']
            self.ints.append('LIMIT')
        for _ in range(draw.randint(0, 3)):
            lines += self.function()
        lines += ['int main(void) {', *self.block(3, 1), '}']
        return '\n'.join(lines) + '\n'

    def function(self):
        name = self.name()
        takes = [self.name() for _ in range(self.random.randint(0, 2))]
        held = list(self.ints), list(self.written)
        self.ints += takes
        self.written += takes
        given = ', '.join(f'int {each}' for each in takes) or 'void'
        lines = [f'int {name}({given}) {{', *self.block(1, 1),
                 f'    return {self.value()};', '}']
        self.ints, self.written = held
        self.functions.append((name, len(takes)))
        return lines


def valid(seed):
    """A program that most often compiles."""
    return _Maker(seed).program()


def broken(seed):
    """A program with something wrong, or only odd, in it."""
    draw = random.Random(f'broken {seed}')
    text = valid(seed)
    for _ in range(draw.randint(1, 2)):
        parts = re.findall(r'\s+|\w+|.', text)
        at = draw.randrange(len(parts))
        kind = draw.randrange(7)
        if kind == 0:
            del parts[at]
        elif kind == 1:
            parts.insert(at, parts[at])
        elif kind == 2:
            other = draw.randrange(len(parts))
            parts[at], parts[other] = parts[other], parts[at]
        elif kind == 3:
            parts = parts[:at]
        elif kind == 4:
            lines = ''.join(parts).split('\n')
            lines.insert(draw.randrange(len(lines)), draw.choice(LINES))
            parts = ['\n'.join(lines)]
        elif kind == 5:
            ending = draw.choice(('\r\n', '\r', '\x0b', '\u2028'))
            parts = [''.join(parts).replace('\n', ending)]
        else:
            parts.insert(at, draw.choice(ODD))
        text = ''.join(parts) or ' '
    return text


# values, types and statements of every kind, to stand where others are wanted
PARTS = ('at', 'cell', 'here', 'grid', 'row', 'grid[0]', '&here', '&grid[1]',
         '*at', '&row[3]', '&row', 'pos()', 'contact()', 'move', 'hold()',
         'halt()', 'main()', '(here, seen)', 'at + 1', 'at - at', '1 + cell',
         '(seen ? here : pos())', '(seen ? at : 0)', '(seen ? hold() : 1)',
         '(seen = 2)', '(here = pos())', '(at++)', '(*at++).x', 'at++->y',
         '(--cell)[1]', 'grid[seen++]', 'grid[seen++].x', 'row[count--]',
         '(pos().y)', 'map(1, 2).flag', 'has_flag()', '!has_flag()',
         '(seen == here)', '(at == &here)', '(cell < at)', '(1 << 31)',
         '(seen >> 31)', '(seen << 32)', '(seen << count)', '(-7 / 2)',
         '(-7 >> 1)', '(seen % 0)', '"all"', 'true', 'LIMIT', 'nothing',
         'row[-1]', 'row[4]', 'cell[9]', '(&here)->x', '(*&seen)', '-here',
         '~at', '!here', '!at', '(seen, count)', 'health', 'recv().a')
ITEMS = ('struct point p = pos();', 'struct point q = {1};', 'return;',
         'struct spot two[3] = {{1, 2}, {3}};', 'int few[3] = {seen, 2};',
         'int *to = &seen;', 'static int kept = 4;', 'static int twice[2] = {5};',
         'static struct spot s = {1, 2};', 'bool sure = seen;', 'sure = 7;',
         'const int K = 3 + 4;', 'const int J = seen;', 'return 1;', 'break;',
         'int seen = seen;', 'bool b = true, *pb = &b;', '*at = pos();',
         'grid[seen++] = grid[0];', 'grid[seen++].x += 2;', '(*at).x++;',
         'row[seen++] <<= 2;', 'at += 1;', 'at *= 2;', 'cell -= seen;',
         'here += 1;', 'row = cell;', 'continue;', 'for (;;) hold();',
         'while (1) { if (seen) break; }', 'do hold(); while (0);',
         'switch (seen) { case 1: case 2: hold(); break; default: halt(); }',
         'switch (seen) { default: hold(); case 3: count = 1; }',
         'switch (seen) { case 1: case 1: ; }', 'switch (at) { }', '{ }',
         'switch (seen) { }', 'for (int i = 0, j = 2; i < j; i++) { continue; }',
         'int big[2000];', 'struct none n;', 'void v;', 'int f(void);',
         'say("nobody at all", 1, 2, 3);', 'say("", 1, 2, 3);', 'say(1, 2, 3, 4);',
         'seen = pos().x + extent().h;', 'move(1, 2);', 'move(here);')
TOPS = ('struct deep { struct spot a; int b; struct point c; };',
        'struct deep far = {{1, 2}, 3, {4, 5}};', 'struct deep fars[2] = {{{1}}};',
        'struct deep { int a; int a; };', 'struct self { struct self s; };',
        'bool flags[3] = {2, 0, 1};', 'int later(int a);', 'int *gp = 0;',
        'struct point twist(struct point p) { p.x = p.y; return p; }',
        'void turned(struct point *p, int by) { p->x += by; if (by) return; by = 1; }',
        'int *where(int a[], bool b) { if (b) return &a[1]; return a; }',
        '_Noreturn void stop(void) { hold(); halt(); }',
        '_Noreturn void on(void) { hold(); }', 'int early(int a) { if (a) return 1; }',
        'int round(int a) { return round(a); }', 'int move(int d) { return d; }',
        'int over(int a) { switch (a) { case 1: return 2; default: return 3; } }',
        'int seen;', 'int say;', 'int huge[1000], more[1000];', 'int n[NEED];')


def mistaken(seed):
    """A program with parts of every kind where they may not belong."""
    draw = random.Random(f'mistaken {seed}')
    lines = valid(seed).split('\n')
    for _ in range(draw.randint(1, 3)):
        kind = draw.randrange(4)
        starts = [at for at, line in enumerate(lines) if line.startswith('int ')
                  and line.endswith('{')] or [0]
        if kind == 0:
            lines.insert(draw.choice(starts), draw.choice(TOPS))
        elif kind == 1:
            inside = [at for at in range(starts[0] + 1, len(lines))
                      if lines[at].startswith('    ')]
            at = draw.choice(inside)
            lines.insert(at, '    ' + draw.choice(ITEMS))
        else:
            at = draw.randrange(starts[0], len(lines))
            words = re.findall(r'\s+|\w+|.', lines[at])
            names = [i for i, word in enumerate(words) if word.isalnum()]
            if names:
                words[draw.choice(names)] = draw.choice(PARTS)
                lines[at] = ''.join(words)
    return '\n'.join(lines)


WORDS = ('A', 'B', 'C', 'F', 'G', 'H', 'x', 'y', 'defined', '__LINE__')
MATHS = (*BINARY, '<<', '>>')
NUMBERS = ('0', '1', '2', '3', '63', '64', '0x10', "'a'", "'\\n'", '08', '017',
           '1.5', '10u', '0x', '9223372036854775807', '9223372036854775808',
           '(-9223372036854775807 - 1)', "'ab'", "'\\q'", "'\u00e9'")
PIECES = ('(', ')', ',', '(', ')', ',', '+', '-', '<', '=', '.', '1', '2e',
          '#', '##', '##', "'a'", '"s"', '/**/', '/* \n */', '\\\n', '  ')


def _condition(draw, depth=3):
    """An expression for `#if`."""
    if depth == 0 or draw.random() < .3:
        kind = draw.randrange(6)
        if kind < 3:
            return draw.choice(NUMBERS[:7] if kind else NUMBERS)
        if kind == 3:
            return draw.choice(('defined {}', 'defined({})')).format(
                draw.choice(WORDS[:6]))
        return draw.choice(('A', 'B', 'C', 'F(1, 2)', 'G(3)', 'x'))
    lower = depth - 1
    kind = draw.randrange(8)
    if kind == 0:
        return draw.choice('-+!~') + ' ' + _condition(draw, lower)
    if kind == 1:
        return ' '.join((_condition(draw, lower), '?', _condition(draw, lower),
                         ':', _condition(draw, lower)))
    made = ' '.join((_condition(draw, lower), draw.choice(MATHS),
                     _condition(draw, lower)))
    return f'({made})' if kind < 5 else made


def _words(draw, most):
    return ''.join(draw.choice((draw.choice(WORDS), draw.choice(PIECES)))
                   + draw.choice(('', ' ')) for _ in range(draw.randint(0, most)))


def _use(draw, depth=2):
    """Words, some of them macros used with arguments."""
    if depth == 0 or draw.random() < .3:
        return draw.choice((*WORDS, '1', '+', '', '"s"'))
    name = draw.choice('FGHABC')
    args = ', '.join(_use(draw, depth - 1) + draw.choice((' ', ' x '))
                     + _use(draw, depth - 1)
                     for _ in range(draw.choice((0, 1, 1, 2, 2, 3))))
    return f'{name}{draw.choice(("", " "))}({args})'


def _define(draw):
    """A macro with nothing wrong with it."""
    name, takes = draw.choice((('F', 'pq'), ('F', 'pq'), ('G', 'p'), ('H', ''),
                               ('A', None), ('B', None), ('C', None)))
    parts = ['A', 'B', 'x', '1', '+', 'F(x, 1)', 'G(B)', 'G', '__LINE__',
             'x ## 1', '/* */', '( A )']
    for each in takes or '':
        parts += [each, each, f'x ## {each}', f'{each} ## 1',
                  f'{each}##{draw.choice(takes)}', f'G({each})', f'({each})']
    body = draw.choice((' ', '  ')).join(
        draw.choice(parts) for _ in range(draw.randint(0, 4)))
    brackets = '' if takes is None else f'({", ".join(takes)})'
    return [f'#undef {name}', f'#define {name}{brackets} {body}']


def _group(draw, depth):
    """Lines, with a whole `#if` among them now and then."""
    lines = []
    for _ in range(draw.randint(1, 4)):
        kind = draw.randrange(20)
        if kind < 5:
            lines += _define(draw)
        elif kind < 9 and depth:
            lines.append(draw.choice((f'#if {_condition(draw, 2)}', '#ifdef A',
                                      '#ifndef x', f'#if {_use(draw)}')))
            lines += _group(draw, depth - 1)
            while draw.random() < .3:
                lines += [f'#elif {_condition(draw, 1)}',
                          *_group(draw, depth - 1)]
            if draw.random() < .5:
                lines += ['#else', *_group(draw, depth - 1)]
            lines.append('#endif')
        elif kind < 18:
            lines.append(_use(draw, 3))
        elif kind == 18:
            lines.append(_words(draw, 5))
        else:
            lines.append(_directive(draw))
    return lines


def _directive(draw):
    """One that may well be wrong, or out of place."""
    kind = draw.randrange(7)
    if kind == 0:
        return f'#define {draw.choice("ABCFGH")} {_condition(draw, 1)}'
    if kind == 1:
        return f'#define {draw.choice(WORDS)}{_words(draw, 6)}'
    if kind == 2:
        return f'#undef {_words(draw, 1)}'
    if kind == 3:
        return draw.choice(('#endif', '#else', '#elif 1', '#if 1'))
    return draw.choice((*LINES, ' # /* x */ error  no \u00e9\u2003', '#error',
                        '#include <stdbool.h>', '#include <unit.h> x',
                        ' #error "\u00e9" \u2003', '#if', '#ifdef',
                        '#undef A B', '#define', '#12'))


def directives(seed):
    """Text that is mostly directives and uses of the macros they define."""
    draw = random.Random(f'directives {seed}')
    lines = [line for _ in range(3) for line in _define(draw)]
    lines += _group(draw, 2) + _group(draw, 2)
    return draw.choice(('\n', '\n', '\n', '\r\n')).join(lines) + '\n'
