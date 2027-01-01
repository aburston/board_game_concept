"""Texts at the edges of what the preprocessor and the compiler take, for two of
each to be compared on: one for each rule and limit it has, and either side of it.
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


# what main may hold: a rule, or a way round one, in each
BODIES = [
    'p[9223372036854775807].a=1;', 'p[4294967296].a=1;', 'p[2147483648].b=1;',
    'q[-9223372036854775807]=1;', 'q[2147483647]=1;', 'p[-1].b=1;',
    'x=-9223372036854775807;', 'x=9223372036854775807+1;',
    'x=9223372036854775807*9223372036854775807;', 'x=~9223372036854775807;',
    'x=-2147483648;', 'x=-(-2147483648);', 'x=(-2147483648)/-1;',
    'x=(-2147483648)%-1;', 'x=(-9223372036854775807-1)/-1;', 'x=1<<31;',
    'x=-1>>31;', 'x=x<<31;', 'x=x>>30;', 'x>>=31;', 'x<<=0;',
    'x=4294967296==0;', 'x=4294967296?1:2;', 'if(4294967296)x=1;',
    'while(4294967296)x=1;', 'x=4294967296&&x;', 'x=x&&4294967296;',
    'x=4294967296||x;', 'switch(x){case 4294967296:hold();}',
    'switch(4294967296){case 1:hold();}', 'int a[4294967296];', 'int a[-1];',
    'const int K=4294967296;x=K;', 'const int K=4294967296;x=K+1;',
    'static int k=4294967296;', 'static bool k=4294967296;', 'p=p+4294967296;',
    'say("\xe9",1,2,3);', 'say("a\xa0b",1,2,3);', 'say("a\u2003",1,2,3);',
    'say("(",1,2,3);', 'say("((",1,2,3);', 'say("\\n",1,2,3);',
    'say("\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409'
    '\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409'
    '\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409'
    '\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409'
    '\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409\U0001f409'
    '\U0001f409\U0001f409\U0001f409\U0001f409",1,2,3);x=1;x=2;x=3;x=4;x=5;',
    'x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x=1;x='
    '1;x=1;x=1;',
    'g[x];', 'g[1];', 'pos();', 'pos().x;', 'return pos();', 'return hold();',
    'return x++;return 2;', 't=p;', 't=x;', 'x=t;', 't=!x;', 't+=2;', 't++;',
    'int q=q;', 'int x=x;', 'const bool B=7;x=B;', 'const int *c=&x;',
    'struct s z={1,2,3};', 'struct s z={{1},2};', 'struct s z=g[1];',
    'struct s z=x;', 'struct s z[2]={g[0],{x}};', 'int z={1};', 'int z[2]=1;',
    'int *z={0};', 'int *z=0;', 'int *z=q;', 'static struct s z=g[0];',
    'static int *z;', 'static int z[3]={0,0,1,};',
    'static struct s z[2]={{0,1},{1}};', 'p->a++;(*p).b--;++p->b;',
    'p++->a=2;', 'p++->a+=2;', 'g[x++]=g[x++];', '*p++=g[0];',
    'g[0]=g[1]=g[2];', '(g[0]);', 'x=(g[0]=g[1],1);', '&x;', '&g;', '&g[1];',
    '&(x+1);', '&x==q;', 'q-p;', 'p-p;', 'p+p;', 'x-p;', 'x+p;', 'p<x;', '!p;',
    'p&&q;', 'p?1:0;', 'x?p:p;', 'x?p:q;', 'x?g[0]:g[1];', '(x?g[0]:g[1]).b;',
    '-t;', 't?t:x;', 'x=t==t;', 'main();', 'foo();', 'foo;', 'x();', 'hold;',
    'hold(1);', 'move();', 'sizeof x;', 'int hold;hold();', 'int main;',
    'for(int i=0;;){break;}', 'for(;;){if(x)continue;hold();}',
    'for(x=0;x<3;x++){if(x)break;if(t)continue;x=2;}',
    'do{if(x)continue;x=1;}while(x);', 'do{if(x)break;}while(1);',
    'while(0){if(x)break;}', 'switch(x){default:for(;;){continue;}}',
    'for(;;)switch(x){case 1:continue;case 2:break;default:x=1;}',
    'for(;;){switch(x){case 1:continue;case 2:x=2;default:x=1;}x=9;}',
    'switch(x){case 1:{break;}case 2:;}',
    'switch(x){case 1:default:case 2:x=1;case 3:;}',
    'switch(x){default:case 2:x=1;}', 'switch(x){default:x=1;case 2:x=3;}',
    'switch(x){case 1:return 1;case 2:halt();case 3:x=1;}',
    'switch(t){case 1:x=1;}', 'switch(p){case 1:x=1;}', 'switch(x){x=1;}',
    'break;', '{continue;}', 'if(x);else;', 'if(x)int y;',
    'x=has_flag()+has_flag();', 'if(has_flag()&&!has_flag())x=1;',
    'x=recv().from;', 'p[1073741824].a=1;', 'p[1073741823].b=1;',
    'p[-1073741824].a=1;', 'p[-1073741825].a=1;',
]

# whole programs
WHOLE = [
    '', ' ', '\n\n', ';', ';;', 'int x;', 'int main(void);',
    'int main(void){}', 'int main(){}', 'void main(void){}',
    'int main(int a){return 1;}', 'int main(void){}\n\n\n',
    'int f(void){return 1;}\x0c\nint main(void){return f();}   \x1c',
    'int main(void){int a;}int main(void){}',
    'int a;int a(void);int main(void){}',
    'int f(void);int f(int a){return a;}int main(void){}',
    'int f(int a,int a);int main(void){}',
    'void f(void){return;f();}int main(void){}',
    'int g(void);int f(void){return g();}int g(void){return f();}int '
    'main(void){}',
    'int main(void){int UP;int up;int dup;int init;}int UP;',
    'struct a{struct b c;};struct b{int a;};int main(void){}',
    'struct a *p;struct a{int b;};int main(void){p->b=1;}',
    'int f(struct z a);int main(void){}', 'struct z f(void);int main(void){}',
    'int a[1024];int b;int main(void){}', 'int a[1024];int main(void){}',
    'int a[1025];int main(void){}',
    'struct s{int a;};static struct s x={4};int i[3]={0,5};int '
    'main(void){static bool b=3;}',
    '_Noreturn int x;int main(void){}', 'int f(const char*a);int main(void){}',
    'void say(const char*a,int b,int c,int d);int '
    'main(void){say("all",1,2,3);}',
    'int f(int *a,int b[3]){return a[0]+b[1];}int x;int '
    'main(void){return f(&x,&x);}',
]


def _in_main(body):
    return ('#include <unit.h>\nstruct s { int a; int b; }; struct s g[3];\n'
            'struct s *p; int *q; int x; bool t;\n'
            f'int main(void) {{\n{body}\n}}\n')


# as deep as they may be, and one deeper
DEEP = [body for n in (31, 32, 33) for body in (
    f'x = {"(" * n}1{")" * n};', f'x = {"g[" * n}x{"].a" * n};',
    f'x = {"x ? " * n}1{" : 2" * n};', f'x = {"!" * n}x;',
    'if (x) {\n' * n + '}' * n)]
# long, which is not to be slow
LONGEST = ['x = x + 1;\n' * 4000, 'g[0] = g[1];\n' * 4000,
           'while (1) {\n' + 'if (x) break;\n' * 4000 + '}',
           'switch (x) {\n' + ''.join(
               f'case {n}: x = 1;\n' for n in range(1000)) + '}',
           'if (x) x = 1;\n' + 'else if (x) x = 2;\n' * 130,
           'x = ' + ' + '.join(['x'] * 130) + ';']
SPACES = [f'say("a{chr(at)}b", 1, 2, 3);' for at in range(0x3100)
          if chr(at).isspace() or 0x1c <= at < 0x21 or 0x2000 <= at < 0x2010]

COMPILED = WHOLE + [
    _in_main(body) for body in BODIES + DEEP + LONGEST + SPACES]
