"""The C preprocessor a unit program passes through before it is compiled.

A program is a subset of C, and C comes with a preprocessor that most people
who have read any already know. This is a cut-down one, in the style of cpp
and on cpp's terms: comments are removed, lines ending in a backslash are
joined, directives on lines beginning `#` are carried out and macros are
expanded, on C preprocessing tokens with C's rules. It offers `#define`
(object-like and function-like, with `##`), `#undef`, `#if` with an integer
constant expression and `defined`, `#ifdef`, `#ifndef`, `#elif`, `#else`,
`#endif`, `#error`, `#include` of the headers the game itself holds, and
`__LINE__`. `#pragma` is ignored. There is no `#` stringising, because the
language has no strings to make, and `#include` never names a file.

Expansion is a pure function of the text: it reads no file (an `#include`
names a header this module holds, never a path), no clock and no
environment, which is what the game's invariant - a turn is a pure function
of the board and the orders - requires of anything between a program's text
and the words that run. Every token remembers the source line it came from
and the macro that produced it, so that a refusal, a listing and a halt all
speak of the text the player wrote; and the work it does is bounded, so a
program cannot make the commit path or the check endpoint do unbounded work.
"""

import pathlib
import re
from collections import namedtuple

from .program import ProgramError

# the most source lines a program may hold, the most tokens one source line
# may expand to, and how deep a macro may expand within a macro. Generous -
# the longest default program is under a hundred lines - and there to stop a
# program making the server do unbounded work. A macro is never expanded
# inside its own expansion, as in C, so these catch fan-out, not recursion
MAX_LINES = 4096
MAX_LINE_TOKENS = 4096
MAX_DEPTH = 64
# the most tokens macros may be replaced by, counting every step on the way, for
# one source line and for a whole program. The limit on a line's tokens is on
# what is left at the end, and a macro that doubles sixty times would never
# get there
MAX_LINE_WORK = 16 * MAX_LINE_TOKENS
MAX_WORK = 64 * MAX_LINE_TOKENS
# how deep an `#if` expression's brackets, signs and `?:` may nest, which is
# well short of how deep Python may call itself
MAX_IF_DEPTH = 32

# one preprocessing token as the compiler reads it. `kind` is name, number,
# char, string, punct or end; `text` its spelling; `line` the source line the
# player wrote it on, or used the macro it came from on; `macro` the
# outermost macro that produced it, or None for a token the player typed;
# `space` whether whitespace stood before it, which is what tells
# `NAME(` from `NAME (` in a #define
Token = namedtuple('Token', 'kind text line macro space')

# a macro: its parameter names (None for an object-like macro), its body as
# tokens, and the line it was defined on
_Macro = namedtuple('_Macro', 'name params body line')


_TOKEN = re.compile(r'''
    (?P<space>\s+)
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<number>\.?[0-9](?:[0-9A-Za-z_.]|[eEpP][+-])*)
  | (?P<char>'(?:\\.|[^\\'\n])+')
  | (?P<string>"(?:\\.|[^\\"\n])*")
  | (?P<punct><<=|>>=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||\+=|-=
             |\*=|/=|%=|&=|\|=|\^=|\#\#|[{}()\[\];,<>=+\-*/%&|^!~?:.\#])
  | (?P<other>.)
''', re.X | re.S)

_NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
_INCLUDE = re.compile(r'^<([A-Za-z0-9_.]+)>$')

_ESCAPES = {'n': 10, 't': 9, 'r': 13, '0': 0, 'a': 7, 'b': 8, 'f': 12,
            'v': 11, '\\': 92, "'": 39, '"': 34, '?': 63}


class _Tok:
    """A token while it is being expanded: a `Token` plus the names of the
    macros it may no longer be expanded by, and how deep in macros it is."""

    __slots__ = ('kind', 'text', 'line', 'macro', 'space', 'hidden', 'depth')

    def __init__(self, kind, text, line, macro=None, space=True,
                 hidden=frozenset(), depth=0):
        self.kind = kind
        self.text = text
        self.line = line
        self.macro = macro
        self.space = space
        self.hidden = hidden
        self.depth = depth

    def copy(self, **changes):
        tok = _Tok(self.kind, self.text, self.line, self.macro, self.space,
                   self.hidden, self.depth)
        for name, value in changes.items():
            setattr(tok, name, value)
        return tok

    def frozen(self):
        return Token(self.kind, self.text, self.line, self.macro, self.space)


# ----------------------------------------------------------- the headers

# the headers a program may include, by the name it includes them under.
# `unit.h` is the game's own, plain C: the directions, the map answers, a
# struct for every sensor that answers more than one number and a prototype
# for every builtin. `stdbool.h` gives `true` and `false` their C values;
# `stdint.h` is accepted and brings in nothing, so that a program which
# compiles here compiles unchanged with a system compiler
# `unit.h` is a file beside this module, so that it can be read, copied and
# given to a C compiler as it is; it is loaded once, here
UNIT_H = (pathlib.Path(__file__).with_name('unit.h')
          .read_text(encoding='utf-8'))

STDBOOL_H = """\
#ifndef STDBOOL_H
#define STDBOOL_H
#define true 1
#define false 0
#endif
"""

HEADERS = {'unit.h': UNIT_H, 'stdbool.h': STDBOOL_H, 'stdint.h': ''}


# ---------------------------------------------------------------- tokens

def number_value(text, line):
    """The value of an integer literal's spelling, or a refusal. None for one
    past what 64 bits hold, which the caller is to refuse.

    Decimal and `0x` hex; no suffix, no octal (a leading zero is a surprise
    waiting to happen) and no fraction or exponent, because every number in
    the language is an int.
    """
    if re.match(r'^0[xX][0-9a-fA-F]+$', text):
        value = int(text[2:], 16)
        return value if value <= IF_MAX else None
    if re.match(r'^[1-9][0-9]*$|^0$', text):
        # by its length first: Python will not make a number of a very long one
        if len(text) > 19 or int(text) > IF_MAX:
            return None
        return int(text)
    if re.match(r'^0[0-9]+$', text):
        digits = text.lstrip('0') or '0'
        says = f"{text}: octal numbers are not supported"
        if len(digits) <= 19:
            # one with an 8 or a 9 in it was never meant as octal
            meant = int(digits, 10 if re.search('[89]', digits) else 8)
            says += f"; write {meant}"
        raise ProgramError(line, says)
    if re.match(r'^[0-9]*\.[0-9]*([eE][+-]?[0-9]+)?$|^[0-9]+[eE][+-]?[0-9]+$',
                text):
        raise ProgramError(
            line, f"{text}: floats are not supported; every number is an int")
    if re.match(r'^[0-9]+[uUlL]+$|^0[xX][0-9a-fA-F]+[uUlL]+$', text):
        raise ProgramError(line, f"{text}: write the number without a suffix")
    raise ProgramError(line, f"{text} is not a number")


def char_value(text, line):
    """The code of a character literal, as `'a'` is written."""
    body = text[1:-1]
    if body.startswith('\\'):
        if len(body) == 2 and body[1] in _ESCAPES:
            return _ESCAPES[body[1]]
        raise ProgramError(line, f"{text}: unknown escape")
    if len(body) != 1:
        raise ProgramError(line, f"{text}: a character literal holds one "
                                 f"character")
    return ord(body)


def quoted(text):
    """A spelling as a refusal shows it: `repr`, but for leaving what is
    outside ASCII as it is, where `repr` asks a table that Python's versions
    do not agree on."""
    quote = '"' if "'" in text and '"' not in text else "'"
    return quote + ''.join(
        '\\' + c if c in (quote, '\\') else
        c if ord(c) >= 0xa0 or c in '\'"' else repr(c)[1:-1]
        for c in text) + quote


def _shown(character):
    """A character as a refusal shows it. One outside ASCII is also named by
    its code, because many of them cannot be seen."""
    code = ord(character)
    return quoted(character) + (f' (U+{code:04X})' if code >= 0xa0 else '')


def _spliced(text):
    """The text as characters paired with their physical lines, comments
    replaced by a space and `\\` line continuations joined.

    Done on characters so that a token after a continuation, or after a
    comment that runs over several lines, still knows the line it stands on.
    """
    chars = []
    line = 1
    at, end = 0, len(text)
    while at < end:
        c = text[at]
        if c == '\\' and at + 1 < end and text[at + 1] == '\n':
            at += 2
            line += 1
            continue
        if c == '\\' and at + 2 < end and text[at + 1:at + 3] == '\r\n':
            at += 3
            line += 1
            continue
        chars.append((c, line))
        if c == '\n':
            line += 1
        at += 1
    # comments, respecting string and character literals
    out = []
    i, n = 0, len(chars)
    while i < n:
        c, at_line = chars[i]
        if c in ('"', "'"):
            quote = c
            out.append(chars[i])
            i += 1
            while i < n and chars[i][0] not in (quote, '\n'):
                if chars[i][0] == '\\' and i + 1 < n:
                    out.append(chars[i])
                    i += 1
                out.append(chars[i])
                i += 1
            if i < n and chars[i][0] == quote:
                out.append(chars[i])
                i += 1
            continue
        if c == '/' and i + 1 < n and chars[i + 1][0] == '/':
            while i < n and chars[i][0] != '\n':
                i += 1
            continue
        if c == '/' and i + 1 < n and chars[i + 1][0] == '*':
            opened = at_line
            i += 2
            closed = False
            while i + 1 < n:
                if chars[i][0] == '*' and chars[i + 1][0] == '/':
                    closed = True
                    break
                if chars[i][0] == '\n':
                    out.append(chars[i])
                i += 1
            if not closed:
                raise ProgramError(opened, "a /* comment is never closed "
                                           "with */")
            i += 2
            out.append((' ', at_line))
            continue
        out.append(chars[i])
        i += 1
    return out


def _tokenise_line(chars, directive_ok=True):
    """The tokens of one logical line, given as (char, line) pairs."""
    text = ''.join(c for c, _ in chars)
    lines = [line for _, line in chars]
    tokens = []
    space = True
    for found in _TOKEN.finditer(text):
        kind = found.lastgroup
        if kind == 'space':
            space = True
            continue
        line = lines[found.start()]
        word = found.group()
        if kind == 'other':
            if word in ('"', "'"):
                raise ProgramError(line, f"a {word} is never closed")
            raise ProgramError(line, f"unexpected character {_shown(word)}")
        tokens.append(_Tok(kind, word, line, None, space))
        space = False
    return tokens


def _lines(chars):
    """The logical lines of the spliced text, each as (char, line) pairs."""
    current = []
    for pair in chars:
        if pair[0] == '\n':
            yield current
            current = []
        else:
            current.append(pair)
    if current:
        yield current


def tokenise(text):
    """A text's tokens with nothing expanded and directives left as they
    stand: the tokeniser alone, for tests and for a `#if` expression."""
    tokens = []
    for chars in _lines(_spliced(text)):
        tokens.extend(_tokenise_line(chars))
    return tokens


def render(tokens):
    """Tokens back as text, one source line per line, spaced as they were:
    what a test compares and what a macro's body is compared by."""
    out = []
    line = None
    for tok in tokens:
        if tok.kind == 'end':
            break
        if tok.line != line:
            if line is not None:
                out.append('\n')
            line = tok.line
        elif tok.space:
            out.append(' ')
        out.append(tok.text)
    return ''.join(out)


# ---------------------------------------------------------- the #if maths

# the numbers `#if` works with: signed 64-bit integers, as in C. A number
# written in an expression, or worked out in one, has to be among them
IF_MIN = -(1 << 63)
IF_MAX = (1 << 63) - 1


class _Evaluator:
    """An integer constant expression, as `#if` takes one."""

    def __init__(self, tokens, line):
        self.tokens = tokens
        self.line = line
        self.at = 0
        self.depth = 0

    def nested(self, part):
        """A part's value, one deeper in."""
        if self.depth == MAX_IF_DEPTH:
            raise ProgramError(
                self.line, f"#if: this nests more than {MAX_IF_DEPTH} deep")
        self.depth += 1
        value = part()
        self.depth -= 1
        return value

    def peek(self):
        return self.tokens[self.at].text if self.at < len(self.tokens) else None

    def take(self):
        tok = self.tokens[self.at]
        self.at += 1
        return tok

    def expect(self, text):
        if self.peek() != text:
            raise ProgramError(self.line, f"#if: expected {text}")
        self.at += 1

    def held(self, value):
        """The value, or a refusal if it is out of range."""
        if not IF_MIN <= value <= IF_MAX:
            raise ProgramError(
                self.line, "#if: a number here does not fit in 64 bits")
        return value

    def evaluate(self):
        if not self.tokens:
            raise ProgramError(self.line, "#if needs an expression")
        value = self.conditional()
        if self.at < len(self.tokens):
            raise ProgramError(
                self.line, f"#if: unexpected {self.tokens[self.at].text}")
        return value

    def conditional(self):
        value = self.binary(0)
        if self.peek() == '?':
            self.take()
            yes = self.nested(self.conditional)
            self.expect(':')
            no = self.nested(self.conditional)
            return yes if value else no
        return value

    LEVELS = [('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='),
              ('<', '>', '<=', '>='), ('<<', '>>'), ('+', '-'),
              ('*', '/', '%')]

    def binary(self, level):
        if level == len(self.LEVELS):
            return self.unary()
        value = self.binary(level + 1)
        while self.peek() in self.LEVELS[level]:
            op = self.take().text
            right = self.binary(level + 1)
            value = self.held(self.apply(op, value, right))
        return value

    def apply(self, op, a, b):
        if op == '||':
            return 1 if (a or b) else 0
        if op == '&&':
            return 1 if (a and b) else 0
        if op == '|':
            return a | b
        if op == '^':
            return a ^ b
        if op == '&':
            return a & b
        if op == '==':
            return 1 if a == b else 0
        if op == '!=':
            return 1 if a != b else 0
        if op == '<':
            return 1 if a < b else 0
        if op == '>':
            return 1 if a > b else 0
        if op == '<=':
            return 1 if a <= b else 0
        if op == '>=':
            return 1 if a >= b else 0
        if op == '<<':
            return a << b if 0 <= b < 64 else 0
        if op == '>>':
            return a >> b if 0 <= b < 64 else 0
        if op == '+':
            return a + b
        if op == '-':
            return a - b
        if op == '*':
            return a * b
        if b == 0:
            raise ProgramError(self.line, "#if: division by zero")
        quotient = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            quotient = -quotient
        return quotient if op == '/' else a - quotient * b

    def unary(self):
        text = self.peek()
        if text == '-':
            self.take()
            return self.held(-self.nested(self.unary))
        if text == '+':
            self.take()
            return self.nested(self.unary)
        if text == '!':
            self.take()
            return 0 if self.nested(self.unary) else 1
        if text == '~':
            self.take()
            return ~self.nested(self.unary)
        return self.primary()

    def primary(self):
        if self.at >= len(self.tokens):
            raise ProgramError(self.line, "#if: the expression ends early")
        tok = self.take()
        if tok.text == '(':
            value = self.nested(self.conditional)
            self.expect(')')
            return value
        if tok.kind == 'number':
            value = number_value(tok.text, self.line)
            return self.held(IF_MAX + 1 if value is None else value)
        if tok.kind == 'char':
            return char_value(tok.text, self.line)
        if tok.kind == 'name':
            # a name that is no macro is 0 in #if, as in C
            return 0
        raise ProgramError(self.line, f"#if: unexpected {tok.text}")


# ----------------------------------------------------------- expansion

class _Preprocessor:
    """One pass over one program's text."""

    def __init__(self, headers):
        self.headers = headers
        self.macros = {}
        self.included = set()
        self.out = []
        self.per_line = {}
        # the tokens macros have been replaced by, for each line and in all
        self.work_on = {}
        self.work = 0
        # the open conditionals: [line of the opener, state, seen #else];
        # state is 'taking' (this group is kept), 'skipping' (no group of
        # the chain kept yet), 'taken' (a group of the chain was kept
        # already) or 'dead' (an enclosing group is not kept)
        self.conditions = []
        # text lines waiting to be expanded together, so that a macro's
        # arguments may run over several lines, as in C
        self.pending = []

    # -- the text

    def text(self, text, at=None):
        """Carry out a text's directives and queue its lines for expansion.
        `at` is the source line every line of it is attributed to - a
        header's lines belong to the #include line."""
        count = 0
        for chars in _lines(_spliced(text)):
            count += 1
            if at is None and count > MAX_LINES:
                raise ProgramError(
                    count, f"a program may hold {MAX_LINES} lines")
            tokens = _tokenise_line(chars)
            if at is not None:
                for tok in tokens:
                    tok.line = at
            if tokens and tokens[0].text == '#':
                self.flush()
                self.directive(tokens, chars)
                continue
            if not self.keeping():
                continue
            self.pending.extend(tokens)
        self.flush()

    def flush(self):
        if self.pending:
            self.emit(self.expand(self.pending))
            self.pending = []

    def emit(self, tokens):
        for tok in tokens:
            count = self.per_line.get(tok.line, 0) + 1
            if count > MAX_LINE_TOKENS:
                raise ProgramError(
                    tok.line, f"the line expands to more than "
                              f"{MAX_LINE_TOKENS} tokens")
            self.per_line[tok.line] = count
            self.out.append(tok)

    def finish(self):
        if self.conditions:
            raise ProgramError(self.conditions[0][0],
                               "#if is never closed with #endif")
        last = self.out[-1].line if self.out else 0
        return [tok.frozen() for tok in self.out] + [
            Token('end', '', last + 1, None, True)]

    # -- the directives

    def keeping(self):
        return all(state == 'taking' for _line, state, _else in self.conditions)

    def directive(self, tokens, chars):
        line = tokens[0].line
        if len(tokens) == 1:
            return      # the null directive
        name_tok = tokens[1]
        rest = tokens[2:]
        name = name_tok.text if name_tok.kind == 'name' else None
        if name in ('if', 'ifdef', 'ifndef'):
            if not self.keeping():
                self.conditions.append([line, 'dead', False])
                return
            if name == 'if':
                keep = self.evaluate(rest, line)
            else:
                if len(rest) != 1 or rest[0].kind != 'name':
                    raise ProgramError(line, f"#{name} takes one name")
                keep = (rest[0].text in self.macros) == (name == 'ifdef')
            self.conditions.append([line, 'taking' if keep else 'skipping',
                                    False])
            return
        if name == 'elif':
            if not self.conditions:
                raise ProgramError(line, "#elif without #if")
            top = self.conditions[-1]
            if top[2]:
                raise ProgramError(line, "#elif after #else")
            if top[1] == 'taking':
                top[1] = 'taken'
            elif top[1] == 'skipping':
                top[1] = 'taking' if self.evaluate(rest, line) else 'skipping'
            return
        if name == 'else':
            if not self.conditions:
                raise ProgramError(line, "#else without #if")
            top = self.conditions[-1]
            if top[2]:
                raise ProgramError(line, "#else after #else")
            top[2] = True
            if top[1] == 'taking':
                top[1] = 'taken'
            elif top[1] == 'skipping':
                top[1] = 'taking'
            return
        if name == 'endif':
            if not self.conditions:
                raise ProgramError(line, "#endif without #if")
            self.conditions.pop()
            return
        if not self.keeping():
            return
        if name == 'define':
            self.define(rest, line)
        elif name == 'undef':
            if len(rest) != 1 or rest[0].kind != 'name':
                raise ProgramError(line, "#undef takes one name")
            self.macros.pop(rest[0].text, None)
        elif name == 'error':
            text = ''.join(c for c, _ in chars).strip()
            found = re.match(r'^#\s*error\b\s*(.*)$', text)
            raise ProgramError(line, (found.group(1).strip() if found else '')
                               or "#error")
        elif name == 'include':
            self.include(rest, chars, line)
        elif name == 'pragma':
            return
        else:
            spelling = name_tok.text
            raise ProgramError(line, f"#{spelling} is not a directive")

    def evaluate(self, tokens, line):
        """The truth of a `#if` expression: `defined` settled, macros
        expanded, and the maths done."""
        settled = []
        at = 0
        while at < len(tokens):
            tok = tokens[at]
            if tok.kind == 'name' and tok.text == 'defined':
                at += 1
                if at < len(tokens) and tokens[at].text == '(':
                    if (at + 2 >= len(tokens) or tokens[at + 1].kind != 'name'
                            or tokens[at + 2].text != ')'):
                        raise ProgramError(line, "defined takes a name in "
                                                 "parentheses")
                    name = tokens[at + 1].text
                    at += 3
                else:
                    if at >= len(tokens) or tokens[at].kind != 'name':
                        raise ProgramError(line, "defined takes a name")
                    name = tokens[at].text
                    at += 1
                settled.append(_Tok('number', '1' if name in self.macros
                                    else '0', line))
                continue
            settled.append(tok)
            at += 1
        expanded = self.expand(settled)
        return _Evaluator(expanded, line).evaluate() != 0

    def define(self, rest, line):
        if not rest or rest[0].kind != 'name':
            raise ProgramError(line, "#define takes a name")
        name = rest[0].text
        if name == 'defined' or name.startswith('__'):
            raise ProgramError(line, f"{name} cannot be defined")
        params = None
        body = rest[1:]
        if body and body[0].text == '(' and not body[0].space:
            params = []
            at = 1
            while True:
                if at >= len(body):
                    raise ProgramError(line, f"#define {name}( is never "
                                             f"closed")
                tok = body[at]
                if tok.text == ')' and not params:
                    at += 1
                    break
                if tok.kind != 'name':
                    raise ProgramError(line, f"#define {name}: {tok.text} "
                                             f"is not a parameter name")
                if tok.text in params:
                    raise ProgramError(line, f"#define {name}: {tok.text} "
                                             f"is named twice")
                params.append(tok.text)
                at += 1
                if at >= len(body):
                    raise ProgramError(line, f"#define {name}( is never "
                                             f"closed")
                if body[at].text == ')':
                    at += 1
                    break
                if body[at].text != ',':
                    raise ProgramError(line, f"#define {name}: expected , "
                                             f"or ) after {tok.text}")
                at += 1
            body = body[at:]
            for tok in body:
                if tok.text == '#':
                    raise ProgramError(
                        line, "# in a macro body makes a string, and the "
                              "language has no strings")
        if body and (body[0].text == '##' or body[-1].text == '##'):
            raise ProgramError(line, "## needs a token on each side")
        macro = _Macro(name, params, body, line)
        held = self.macros.get(name)
        if held is not None and not self.same(held, macro):
            raise ProgramError(
                line, f"{name} is already defined, on line {held.line}; "
                      f"#undef it first")
        self.macros[name] = macro

    @staticmethod
    def same(a, b):
        return (a.params == b.params
                and [(t.kind, t.text) for t in a.body]
                == [(t.kind, t.text) for t in b.body]
                and [t.space for t in a.body[1:]] == [t.space for t in b.body[1:]])

    def include(self, rest, chars, line):
        text = ''.join(c for c, _ in chars).strip()
        found = re.match(r'^#\s*include\s*(.*)$', text)
        target = found.group(1).strip() if found else ''
        header = _INCLUDE.match(target)
        if not header:
            raise ProgramError(
                line, "#include takes a header the game holds, as <unit.h>; "
                      "only the built-in headers can be included")
        name = header.group(1)
        if name not in self.headers:
            raise ProgramError(
                line, f"there is no header <{name}>; only the built-in "
                      f"headers can be included")
        if name in self.included:
            return
        self.included.add(name)
        self.text(self.headers[name], at=line)

    # -- macro expansion

    def expand(self, tokens):
        """The tokens with every macro expanded, rescanning each expansion in
        place as C does; the hide sets stop a macro expanding inside its own
        expansion."""
        tokens = list(tokens)
        at = 0
        while at < len(tokens):
            tok = tokens[at]
            if tok.kind != 'name':
                at += 1
                continue
            if tok.text == '__LINE__' and '__LINE__' not in tok.hidden:
                tokens[at] = _Tok('number', str(tok.line), tok.line,
                                  tok.macro, tok.space, tok.hidden, tok.depth)
                at += 1
                continue
            macro = self.macros.get(tok.text)
            if macro is None or tok.text in tok.hidden:
                at += 1
                continue
            if macro.params is None:
                replacement = self.substitute(macro, None, tok)
                tokens[at:at + 1] = replacement
                continue
            # a function-like macro needs its ( ; without one its name is
            # just a word, as in C
            close, args = self.arguments(tokens, at + 1, macro, tok)
            if args is None:
                at += 1
                continue
            replacement = self.substitute(macro, args, tok)
            tokens[at:close] = replacement
        return tokens

    def arguments(self, tokens, at, macro, use):
        """The arguments of a use of a function-like macro whose name is
        just before `at`: (index after the closing paren, args), or
        (at, None) when no ( follows."""
        if at >= len(tokens) or tokens[at].text != '(':
            return at, None
        args = [[]]
        depth = 0
        at += 1
        while at < len(tokens):
            tok = tokens[at]
            if tok.text == '(':
                depth += 1
            elif tok.text == ')':
                if depth == 0:
                    if args == [[]] and not macro.params:
                        args = []
                    if len(args) != len(macro.params):
                        raise ProgramError(
                            use.line, f"{macro.name} takes "
                                      f"{len(macro.params)} argument(s), "
                                      f"not {len(args)}")
                    return at + 1, args
                depth -= 1
            elif tok.text == ',' and depth == 0:
                args.append([])
                at += 1
                continue
            args[-1].append(tok)
            at += 1
        raise ProgramError(use.line, f"{macro.name}( is never closed")

    def worked(self, tokens, line):
        """Count tokens a macro is replaced by, refusing what would go on and
        on. Counted as they are made, before there are too many to hold."""
        on_line = self.work_on.get(line, 0) + len(tokens)
        if on_line > MAX_LINE_WORK:
            raise ProgramError(line, f"the line expands to more than "
                                     f"{MAX_LINE_TOKENS} tokens")
        self.work_on[line] = on_line
        self.work += len(tokens)
        if self.work > MAX_WORK:
            raise ProgramError(line, f"the program's macros expand to more "
                                     f"than {MAX_WORK} tokens by here")

    def substitute(self, macro, args, use):
        """The body of a macro for one use of it: parameters replaced, `##`
        pasted, every token attributed to the use's line and hidden from the
        macro's own name."""
        depth = use.depth + 1
        if depth > MAX_DEPTH:
            raise ProgramError(
                use.line, f"macros nest more than {MAX_DEPTH} deep")
        hidden = use.hidden | {macro.name}
        outer = use.macro or macro.name
        by_name = dict(zip(macro.params or (), args or ()))
        expanded_args = {}

        def param(tok, raw):
            # an argument's tokens keep their own origin: they are what the
            # player wrote, not what the macro says
            if raw:
                tokens = [t.copy() for t in by_name[tok.text]]
            else:
                if tok.text not in expanded_args:
                    expanded_args[tok.text] = self.expand(
                        [t.copy(depth=max(t.depth, depth))
                         for t in by_name[tok.text]])
                tokens = [t.copy() for t in expanded_args[tok.text]]
            if tokens:
                tokens[0].space = tok.space
            return tokens

        body = macro.body
        pieces = []       # lists of tokens, one per body token, pasted later
        for index, tok in enumerate(body):
            if tok.kind == 'name' and tok.text in by_name:
                beside = ((index > 0 and body[index - 1].text == '##')
                          or (index + 1 < len(body)
                              and body[index + 1].text == '##'))
                pieces.append(param(tok, raw=beside))
            else:
                pieces.append([tok.copy(macro=outer)])
            self.worked(pieces[-1], use.line)
        # paste
        out = []
        index = 0
        while index < len(pieces):
            if len(pieces[index]) == 1 and pieces[index][0].text == '##' \
                    and body[index].text == '##':
                left = out.pop() if out else None
                right = pieces[index + 1] if index + 1 < len(pieces) else []
                first = right[0] if right else None
                if left is None and first is None:
                    index += 2
                    continue
                if left is None:
                    out.extend(right)
                elif first is None:
                    out.append(left)
                else:
                    joined = _tokenise_line(
                        [(c, use.line) for c in left.text + first.text])
                    if len(joined) != 1:
                        raise ProgramError(
                            use.line, f"pasting {left.text} and "
                                      f"{first.text} does not make a token")
                    pasted = joined[0]
                    pasted.space = left.space
                    pasted.macro = outer
                    out.append(pasted)
                    out.extend(right[1:])
                index += 2
                continue
            out.extend(pieces[index])
            index += 1
        result = []
        for index, tok in enumerate(out):
            tok.line = use.line
            tok.hidden = tok.hidden | hidden
            tok.depth = max(tok.depth, depth)
            result.append(tok)
        if result:
            result[0].space = use.space
        return result


def preprocess(text, headers=None):
    """A program's text as the tokens the compiler reads: comments gone,
    directives carried out, macros expanded, every token knowing its source
    line and the macro it came from, and an `end` token last.

    `headers` is what `#include` may name; the game's own by default.
    Raises `ProgramError` naming the line of whatever is refused.
    """
    pre = _Preprocessor(HEADERS if headers is None else headers)
    pre.text(text or '')
    return pre.finish()
