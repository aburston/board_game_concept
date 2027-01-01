"""Programs made up from a seed, for two compilers to be compared on.

`valid` makes programs of the language's every construct, most of which
compile; `broken` spoils one. The same seed gives the same program.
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
