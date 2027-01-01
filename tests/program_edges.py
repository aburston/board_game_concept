"""Texts at the edges of what the preprocessor takes, for two of them to be
compared on: one for each rule and limit it has, and either side of it.
"""


def _doubling(times):
    return '#define A0 x\n' + ''.join(
        f'#define A{n} A{n - 1} A{n - 1}\n' for n in range(1, times + 1))


def _nested(times):
    return '#define F(x) x\n' + 'F(' * times + '1' + ')' * times


def _condition(deep):
    return f'#if {deep}\ny\n#endif'


# more than there is room to write out
LONG = [
    _doubling(60) + 'A60',
    _doubling(40) + '#define N(x)\n#define D(x) N(x)\nD(A40)',
    _doubling(10) + 'A10\n' * 200,
    'x ' * 4096, 'x ' * 4097, 'x ' * 4096 + '\\\ny',
    'int a;\n' * 4096, 'int a;\n' * 4097, '\n' * 5000,
    _nested(60), _nested(64), _nested(65), _nested(70),
    *(_condition('(' * n + '1' + ')' * n) for n in (32, 33)),
    *(_condition(f'{sign} ' * n + '1') for sign in '-+!~' for n in (32, 33)),
    *(_condition('1 ? 1 : ' * n + '1') for n in (32, 33)),
    *(_condition('1 ? ' * n + '1' + ' : 1' * n) for n in (32, 33)),
    _condition('9' * 5000), _condition('0' + '7' * 30),
    _condition('0' + '7' * 19), _condition('0' * 30 + '1'),
]

SHORT = [
    '', '\x00', 'a\\', 'a\\\r\nb', '/', '/*', '/**', '/*/', '/*a*', '//',
    '"\\"', "'\\'", "''", '"\\', "'\\\xe9'", '/\\\n/ x\ny',
    '/\\\n* x *\\\n/ y', '#', '#\n#', '# 1', '#if (', '#if ((1)', '#if 1 2',
    '#if "a"', '#if )', '#if -', '#if 1 ?', '#if 1 ? 2', '#if 1 2\n',
    '#if 1\n#elif\n#endif', '#if 0\n#elif\n#endif', '#if 0\n"\n#endif',
    '#if 0\n#foo\n#if (\n#else\n#else\n#endif\n#endif',
    '#define F(a,b) x a##b\nF(,c) F(a,) F(,)', '#define F() 1\nF() F( ) F(1)',
    '#define F(a) a\nF() F(()) F((,)) F(,)', '#define F(a) a\nF\n(1\n,2)',
    '#define F(a) a F\nF(1)(2)',
    '#define f(a) a*g\n#define g(a) f(a)\nf(2)(9)',
    '#define A B\n#define B A\nA B',
    '#define E\n#define F(a) a##E##1\nF(E) E E', '#define X a ## ## b\nX',
    '#define X(a) ## a', '#define X a##1.5##b\nX', '#define S "a" ## "b"\nS',
    "#define S ' ## '\nS", '#define S(a,b) a##b\nS(\xe9,1)',
    '#define S(a,b) a##b\nS("\xe9",x)', '#if 9223372036854775807+1',
    '#if (-9223372036854775807-1)/-1\n#endif',
    '#if (-9223372036854775807-1)%-1\n#endif',
    '#if -(-9223372036854775807-1)\n#endif', '#if (-1<<63)<0\ny\n#endif',
    '#if 1<<63\n#endif', '#if 1<<-1\n#endif',
    '#if (-7/2==-3)&&(-7%2==-1)&&(-7>>1==-4)\ny\n#endif',
    '#if 0xffffffffffffffff\n#endif', '#if 0x7fffffffffffffff\ny\n#endif',
    '#if 0x00000000000000000000001\ny\n#endif',
    '#if 0000000000000000000000000000001\n#endif',
    '#if 0777777777777777777777777777777\n#endif', '#if 1/0\n#endif',
    '#if 1||1/0\n#endif', "#if '\U0001f409'==0x1f409\ny\n#endif",
    "#if '\\''==39\ny\n#endif", '#if 1e5', '#if .5', '#if 1.', '#if 1.e',
    '#if 1e', '#if 1.5.5', '#if 0xg', '#if 10ux', '#if 0x1u', '#if 1_0',
    '#include <unit.h>\n#include <unit.h>\nVALUE NORTH',
    '#include <stdbool.h>\n#define true 2',
    '#include <stdbool.h>\n#define true 1\ntrue', '#include NAME', '#include',
    '#include <>', '#include <a b>', '#include <unit.h', '#include<unit.h>x',
    '#define A 1\n#define A  1\n#define A(x) 1',
    '#define A 1 +2\n#define A 1 + 2', '#define A(x,y) 1\n#define A(y,x) 1',
    '#define __LINE__ 1', '#define defined', '#define A(', '#define A(x',
    '#define A(x,', '#define A(x,)', '#define A(,)', '#define A(1)',
    '#define A(x y)', '#define A(x,x)', '#define A (x)\nA', '#define A(x) #x',
    '#define A #x\nA', '#pragma \xe9', '#pragma once "x"\ny',
    '\xa0x\u3000y\u2028z\x85w\x1cq\u180e', '\ufeffint', '#error',
    '#error   a  b  ', '#error/**/x', '# error "\xe9"\xa0', '#ifdef A B',
    '#undef', 'x\n__LINE__ \\\n__LINE__ /*\n*/ __LINE__',
    '#define L __LINE__\n\nL', '#define P(x) __LINE__ x\nP(\n__LINE__\n)', '$',
    '`', '\x7f', '\u202e', '\uffff', '\U0010ffff', '\xad',
    '#define F(a) a\n#if F(\n1)\n#endif',
    '#define defined2 defined A\n#if defined2\n#endif', '#if defined\n#endif',
    '#if defined(\n#endif', '#if defined(A\n#endif', '#if defined A B\n#endif',
    '#if defined 1\n#endif',
]

EDGES = SHORT + LONG
