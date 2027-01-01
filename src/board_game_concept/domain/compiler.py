"""The compiler from a program's C to the Forth the unit machine runs.

A unit program is written in a subset of C - `int` and `bool`, structs of
them, fixed arrays, pointers to cells, functions that never recurse, `if`
`else` `while` `do` `for` `switch` `break` `continue` `return`, the ternary
and C's operators with C's meaning - and this turns it into the text of the
machine's own language, which `program.Program` then compiles as it would a
program a player had written by hand. Forth text is the boundary on purpose:
the machine's compiler stays the one authority on words, costs and
structure, the output is what a player reads when they ask for the machine
code, and a mistake here that emits something unbalanced is caught before it
runs.

What the machine would fault on is refused here instead: an expression
deeper than the data stack, calls nested deeper than the return stack, more
memory than there is. There is no recursion, so every variable - a global,
a parameter, a local - has a cell of its own, which is what makes a variable
read cost a fetch and nothing more. Every word emitted remembers the source
line of the token it came from, so a listing prices the C a line at a time
and a halt is traced to the line the player wrote.
"""

import re
from collections import namedtuple

from . import blood, preprocessor
from .preprocessor import char_value, number_value, preprocess, quoted
from .program import (CALL_DEPTH, CALL_TICKS, CELL_BITS, CELL_MAX, CELL_MIN,
                      CONSTANTS, DATA_DEPTH, MAX_SLEEP, MEMORY_CELLS,
                      NUMBER_TICKS, Program, ProgramError, TICKS,
                      TICKS_PER_COMPUTE, wrap)


# limits on what a program may ask of the compiler itself, generous beside
# what the machine will run. Without them a few lines of C could keep the
# server at work for hours, or call deeper than Python allows, which would be
# a fault of the server's and not a refusal
MAX_NEST = 32             # brackets, blocks, loops and branches in each other
MAX_TALL = 128            # operations on the way down an expression
MAX_ELSE_IFS = 128
MAX_CELLS = 64 * MEMORY_CELLS     # counted before the program is refused
MAX_WORDS = 1 << 17       # of machine code

# ----------------------------------------------------------------- types

# a type is a tuple: ('int',), ('bool',), ('void',), ('struct', name),
# ('ptr', target), ('array', element, count), and ('string',) for the one
# place C needs a string, the recipient `say` takes
INT = ('int',)
BOOL = ('bool',)
VOID = ('void',)
STRING = ('string',)


def is_cell(t):
    """Whether a value of the type is one cell: an int, a bool or a pointer."""
    return t[0] in ('int', 'bool', 'ptr')


def is_number(t):
    return t[0] in ('int', 'bool')


def spell(t):
    """A type as a player writes it, for a message."""
    if t[0] == 'struct':
        return f"struct {t[1]}"
    if t[0] == 'ptr':
        return f"{spell(t[1])} *"
    if t[0] == 'array':
        return f"{spell(t[1])}[{t[2]}]"
    if t[0] == 'string':
        return 'const char *'
    return t[0]


# the names the subset does not take, and what to say about each. A keyword
# of C that the language lacks is refused by name, so the message says what
# is missing rather than that a token was unexpected
UNSUPPORTED = {
    'float': "floats are not supported; every number is an int",
    'double': "double is not supported; every number is an int",
    'char': "char is not supported; the language has no strings or "
            "characters, only ints (a character literal such as 'a' is an "
            "int)",
    'unsigned': "unsigned is not supported; every number is a signed 32-bit "
                "int",
    'signed': "signed is not needed; every number is a signed 32-bit int",
    'long': "long is not supported; every number is a 32-bit int",
    'short': "short is not supported; every number is a 32-bit int",
    'enum': "enum is not supported; name numbers with #define or const int",
    'union': "union is not supported",
    'typedef': "typedef is not supported",
    'extern': "extern is not supported; a program is one file",
    'register': "register is not needed",
    'volatile': "volatile is not needed",
    'auto': "auto is not supported",
    'inline': "inline is not needed; every function is a definition of the "
              "machine",
    'restrict': "restrict is not needed",
    '_Bool': "write bool, from <stdbool.h>",
    'sizeof': "sizeof is not supported; every value is a cell",
    'goto': "goto is not supported",
    '_Alignas': "_Alignas is not supported",
    '_Alignof': "_Alignof is not supported",
    '_Atomic': "_Atomic is not supported",
    '_Static_assert': "_Static_assert is not supported; use #if and #error",
    '_Thread_local': "_Thread_local is not supported",
    '_Complex': "complex numbers are not supported",
    '_Generic': "_Generic is not supported",
}

KEYWORDS = {'int', 'bool', 'void', 'struct', 'const', 'static', '_Noreturn',
            'if', 'else', 'while', 'do', 'for', 'switch', 'case', 'default',
            'break', 'continue', 'return'} | set(UNSUPPORTED)


# ------------------------------------------------------------------- AST

# expressions; every node carries the line of the token it begins at and
# the macro that token came from, for the message if it is refused. `tall` is
# how many operations deep the expression under it goes
Num = namedtuple('Num', 'value line macro')
Str = namedtuple('Str', 'text line macro')
Name = namedtuple('Name', 'name line macro')
Unary = namedtuple('Unary',
                   'op operand line macro tall', defaults=(1,))
Binary = namedtuple('Binary',
                    'op left right line macro tall', defaults=(1,))
Assign = namedtuple('Assign',
                    'op target value line macro tall', defaults=(1,))
Cond = namedtuple('Cond',
                  'test yes no line macro tall', defaults=(1,))
Call = namedtuple('Call',
                  'name args line macro tall', defaults=(1,))
Index = namedtuple('Index',
                   'base index line macro tall', defaults=(1,))
Field = namedtuple('Field',
                   'base field arrow line macro tall', defaults=(1,))
Comma = namedtuple('Comma',
                   'left right line macro tall', defaults=(1,))
InitList = namedtuple('InitList', 'items line macro')

# statements
Block = namedtuple('Block', 'items line end')
Decl = namedtuple('Decl', 'type name init const static line macro')
ExprStmt = namedtuple('ExprStmt', 'expr line')
If = namedtuple('If', 'test then otherwise line')
While = namedtuple('While', 'test body line')
DoWhile = namedtuple('DoWhile', 'body test line')
For = namedtuple('For', 'init test step body line')
Switch = namedtuple('Switch', 'value groups line')
Group = namedtuple('Group', 'labels items line')      # labels: Num or None
Break = namedtuple('Break', 'line macro')
Continue = namedtuple('Continue', 'line macro')
Return = namedtuple('Return', 'value line macro')
Empty = namedtuple('Empty', 'line')

# the top level
StructDef = namedtuple('StructDef', 'name fields line')   # fields: (type, name, line)
FuncDef = namedtuple('FuncDef', 'ret name params body noreturn line macro')


def _error(tok, message):
    """A refusal at a token: the message names the macro it came from."""
    macro = getattr(tok, 'macro', None)
    if macro:
        message = f"{message} (from the macro {macro})"
    return ProgramError(tok.line, message)


class _Parser:
    """A recursive-descent parser for the subset."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.at = 0
        self.last = tokens[0]
        self.depth = 0

    # -- its limits

    def nested(self, part):
        """A part read one deeper in."""
        if self.depth == MAX_NEST:
            raise _error(self.peek(),
                         f"this nests more than {MAX_NEST} deep")
        self.depth += 1
        made = part()
        self.depth -= 1
        return made

    @staticmethod
    def over(node, *parts):
        """An operation, knowing how tall it stands on its parts."""
        tall = 1 + max(getattr(part, 'tall', 1) for part in parts)
        if tall > MAX_TALL:
            raise _error(node, f"this expression is more than {MAX_TALL} "
                               f"operations deep; split it")
        return node._replace(tall=tall)

    # -- the stream

    def peek(self, ahead=0):
        index = min(self.at + ahead, len(self.tokens) - 1)
        return self.tokens[index]

    def next(self):
        tok = self.tokens[self.at]
        if tok.kind != 'end':
            self.at += 1
        self.last = tok
        return tok

    def is_at(self, text, ahead=0):
        tok = self.peek(ahead)
        return tok.kind in ('name', 'punct') and tok.text == text

    def accept(self, text):
        if self.is_at(text):
            return self.next()
        return None

    def expect(self, text, what=None):
        tok = self.peek()
        if self.is_at(text):
            return self.next()
        if text == ';':
            # a missing semicolon is wanted at the end of the line before,
            # where the player will look for it
            raise _error(self.last, "expected ';'")
        if tok.kind == 'end':
            raise ProgramError(tok.line, f"expected {what or quoted(text)} at "
                                         f"the end of the program")
        raise _error(tok, f"expected {what or quoted(text)} before "
                          f"{quoted(tok.text)}")

    def unexpected(self, tok):
        if tok.kind == 'end':
            return ProgramError(tok.line, "the program ends early")
        if tok.kind == 'name' and tok.text in UNSUPPORTED:
            return _error(tok, UNSUPPORTED[tok.text])
        if tok.kind == 'string':
            return _error(tok, "a string can only be the recipient of say")
        return _error(tok, f"unexpected {quoted(tok.text)}")

    def name(self, what):
        tok = self.peek()
        if tok.kind != 'name':
            raise self.unexpected(tok) if tok.kind != 'punct' else _error(
                tok, f"expected {what} before {quoted(tok.text)}")
        if tok.text in UNSUPPORTED:
            raise _error(tok, UNSUPPORTED[tok.text])
        if tok.text in KEYWORDS:
            raise _error(tok, f"{tok.text} is a keyword and cannot be "
                              f"{what}")
        return self.next()

    # -- types

    def at_type(self):
        """Whether a declaration starts here."""
        tok = self.peek()
        if tok.kind != 'name':
            return False
        if tok.text in ('int', 'bool', 'void', 'const', 'static',
                        '_Noreturn'):
            return True
        if tok.text == 'struct':
            return True
        return tok.text in ('float', 'double', 'char', 'unsigned', 'signed',
                            'long', 'short', 'enum', 'union', 'typedef',
                            'extern', 'register', 'volatile', 'auto',
                            'inline', '_Bool', '_Atomic', '_Thread_local',
                            '_Alignas', '_Complex')

    def specifiers(self):
        """`const`, `static` and `_Noreturn` in any order, then the base
        type. Returns (type, const, static, noreturn)."""
        const = static = noreturn = False
        while True:
            tok = self.peek()
            if tok.kind != 'name':
                break
            if tok.text == 'const':
                const = True
            elif tok.text == 'static':
                static = True
            elif tok.text == '_Noreturn':
                noreturn = True
            else:
                break
            self.next()
        tok = self.peek()
        if tok.kind != 'name':
            raise _error(tok, f"expected a type before {quoted(tok.text)}")
        if tok.text in UNSUPPORTED:
            raise _error(tok, UNSUPPORTED[tok.text])
        if tok.text == 'int':
            self.next()
            base = INT
        elif tok.text == 'bool':
            self.next()
            base = BOOL
        elif tok.text == 'void':
            self.next()
            base = VOID
        elif tok.text == 'struct':
            self.next()
            name = self.name('a struct name')
            base = ('struct', name.text)
        else:
            raise _error(tok, f"expected a type before {quoted(tok.text)}")
        # trailing const, as in `int const x`
        while self.accept('const'):
            const = True
        return base, const, static, noreturn

    def pointer(self, base):
        """The `*`s of a declarator."""
        while self.is_at('*'):
            star = self.next()
            if base[0] == 'ptr':
                raise _error(star, "a pointer to a pointer is not supported")
            if base[0] == 'void':
                raise _error(star, "void * is not supported")
            base = ('ptr', base)
            while self.accept('const'):
                pass
        return base

    def array_size(self, name_tok):
        """`[n]` after a declarator's name, once."""
        if not self.is_at('['):
            return None
        self.next()
        if self.is_at(']'):
            raise _error(name_tok, f"{name_tok.text}[] needs its size; an "
                                   f"array has a fixed size")
        size = self.expression(assignment=True)
        self.expect(']')
        if self.is_at('['):
            raise _error(name_tok, "only one-dimensional arrays are "
                                   "supported")
        return size

    # -- the top level

    def program(self):
        items = []
        while self.peek().kind != 'end':
            items.extend(self.top_level())
        return items

    def top_level(self):
        tok = self.peek()
        if self.is_at(';'):
            self.next()
            return []
        if not self.at_type():
            if tok.kind == 'name' and tok.text not in KEYWORDS:
                raise _error(tok, f"expected a declaration before "
                                  f"{quoted(tok.text)}; a program is declarations "
                                  f"and functions, with int main(void) run "
                                  f"every turn")
            raise self.unexpected(tok)
        # a struct definition
        if self.is_at('struct') and self.peek(1).kind == 'name' \
                and self.is_at('{', 2):
            return [self.struct_definition()]
        base, const, static, noreturn = self.specifiers()
        # a function
        if self.peek().kind == 'name' and self.is_at('(', 1) \
                or self.is_at('*') and self.peek(1).kind == 'name' \
                and self.is_at('(', 2):
            ret = self.pointer(base)
            name = self.name('a function name')
            return [self.function(ret, name, noreturn, const)]
        if noreturn:
            raise _error(tok, "_Noreturn belongs on a function")
        if base[0] == 'void':
            raise _error(tok, "a variable cannot be void")
        return self.declarators(base, const, static, tok)

    def struct_definition(self):
        self.next()                        # struct
        name = self.name('a struct name')
        self.expect('{')
        fields = []
        while not self.is_at('}'):
            if self.peek().kind == 'end':
                raise _error(name, f"struct {name.text} is never closed "
                                   f"with }}")
            tok = self.peek()
            base, const, static, noreturn = self.specifiers()
            if const or static or noreturn:
                raise _error(tok, "a struct field is a plain int, bool or "
                                  "struct")
            if base[0] == 'void':
                raise _error(tok, "a struct field cannot be void")
            while True:
                ftype = self.pointer(base)
                if ftype[0] == 'ptr':
                    raise _error(tok, "a struct field cannot be a pointer")
                fname = self.name('a field name')
                if self.is_at('['):
                    raise _error(fname, "an array cannot be a struct field")
                if self.is_at('='):
                    raise _error(fname, "a struct field takes no initialiser")
                fields.append((ftype, fname.text, fname.line))
                if not self.accept(','):
                    break
            self.expect(';')
        self.next()                        # }
        self.expect(';')
        if not fields:
            raise _error(name, f"struct {name.text} has no fields")
        return StructDef(name.text, fields, name.line)

    def declarators(self, base, const, static, first):
        """`type a, *b, c[3] = {...};` as one Decl per name."""
        decls = []
        while True:
            dtype = self.pointer(base)
            name = self.name('a name')
            if self.is_at('('):
                raise _error(name, "a function cannot be declared inside "
                                   "another, or in a list of variables")
            size = self.array_size(name)
            if size is not None:
                dtype = ('array', dtype, size)
            init = None
            if self.accept('='):
                init = self.initialiser()
            decls.append(Decl(dtype, name.text, init, const, static,
                              name.line, name.macro))
            if not self.accept(','):
                break
        self.expect(';')
        return decls

    def initialiser(self):
        if self.is_at('{'):
            brace = self.next()
            items = []
            while not self.is_at('}'):
                items.append(self.nested(self.initialiser))
                if not self.accept(','):
                    break
            self.expect('}')
            return InitList(items, brace.line, brace.macro)
        return self.expression(assignment=True)

    def function(self, ret, name, noreturn, const):
        self.expect('(')
        params = []
        if self.is_at('void') and self.is_at(')', 1):
            self.next()
        elif not self.is_at(')'):
            while True:
                tok = self.peek()
                if tok.kind == 'name' and tok.text == 'const' \
                        and self.is_at('char', 1):
                    # `const char *to`: the recipient say takes, and the one
                    # place a string stands in the language
                    self.next()
                    self.next()
                    self.expect('*')
                    pname = self.name('a parameter name')
                    params.append((STRING, pname.text, pname.line))
                else:
                    base, pconst, pstatic, pnoreturn = self.specifiers()
                    if pstatic or pnoreturn:
                        raise _error(tok, "a parameter is a plain type")
                    if base[0] == 'void':
                        raise _error(tok, "a parameter cannot be void")
                    ptype = self.pointer(base)
                    pname = self.name('a parameter name')
                    if self.is_at('['):
                        self.next()
                        if not self.is_at(']'):
                            self.expression(assignment=True)
                        self.expect(']')
                        # an array parameter is a pointer, as in C
                        ptype = ('ptr', ptype)
                    params.append((ptype, pname.text, pname.line))
                if not self.accept(','):
                    break
        self.expect(')')
        if self.accept(';'):
            return FuncDef(ret, name.text, params, None, noreturn, name.line,
                           name.macro)
        if not self.is_at('{'):
            raise _error(self.peek(), f"expected ; or {{ after "
                                      f"{name.text}(...)")
        body = self.block()
        return FuncDef(ret, name.text, params, body, noreturn, name.line,
                       name.macro)

    # -- statements

    def block(self):
        opener = self.expect('{')
        items = []
        while not self.is_at('}'):
            if self.peek().kind == 'end':
                raise _error(opener, "{ is never closed with }")
            items.extend(self.block_item())
        closer = self.next()
        return Block(items, opener.line, closer.line)

    def block_item(self):
        """A declaration or a statement inside a block."""
        if self.at_type():
            tok = self.peek()
            if self.is_at('struct') and self.peek(1).kind == 'name' \
                    and self.is_at('{', 2):
                raise _error(tok, "define a struct at the top of the "
                                  "program, outside any function")
            base, const, static, noreturn = self.specifiers()
            if noreturn:
                raise _error(tok, "_Noreturn belongs on a function")
            if base[0] == 'void':
                raise _error(tok, "a variable cannot be void")
            return self.declarators(base, const, static, tok)
        return [self.statement()]

    def body(self):
        """The statement a branch or a loop holds."""
        return self.nested(self.block if self.is_at('{') else self.statement)

    def statement(self, else_ifs=0):
        tok = self.peek()
        if tok.kind == 'punct':
            if tok.text == '{':
                return self.nested(self.block)
            if tok.text == ';':
                self.next()
                return Empty(tok.line)
        if tok.kind == 'name':
            if tok.text == 'if':
                self.next()
                self.expect('(')
                test = self.expression()
                self.expect(')')
                then = self.body()
                otherwise = None
                if self.accept('else'):
                    if not self.is_at('if'):
                        otherwise = self.body()
                    elif else_ifs == MAX_ELSE_IFS:
                        raise _error(self.peek(), f"more than {MAX_ELSE_IFS} "
                                                  f"else ifs in a row")
                    else:
                        otherwise = self.statement(else_ifs + 1)
                return If(test, then, otherwise, tok.line)
            if tok.text == 'while':
                self.next()
                self.expect('(')
                test = self.expression()
                self.expect(')')
                return While(test, self.body(), tok.line)
            if tok.text == 'do':
                self.next()
                body = self.body()
                self.expect('while')
                self.expect('(')
                test = self.expression()
                self.expect(')')
                self.expect(';')
                return DoWhile(body, test, tok.line)
            if tok.text == 'for':
                return self.for_loop()
            if tok.text == 'switch':
                return self.switch()
            if tok.text == 'break':
                self.next()
                self.expect(';')
                return Break(tok.line, tok.macro)
            if tok.text == 'continue':
                self.next()
                self.expect(';')
                return Continue(tok.line, tok.macro)
            if tok.text == 'return':
                self.next()
                value = None
                if not self.is_at(';'):
                    value = self.expression()
                self.expect(';')
                return Return(value, tok.line, tok.macro)
            if tok.text in ('case', 'default'):
                raise _error(tok, f"{tok.text} belongs inside a switch")
            if tok.text == 'else':
                raise _error(tok, "else without an if")
            if tok.text in UNSUPPORTED:
                raise _error(tok, UNSUPPORTED[tok.text])
            if tok.text in ('int', 'bool', 'struct', 'const', 'static'):
                raise _error(tok, "a declaration cannot stand here")
            if self.peek(1).kind == 'punct' and self.peek(1).text == ':' \
                    and tok.text not in KEYWORDS:
                raise _error(tok, "labels and goto are not supported")
        expr = self.expression()
        self.expect(';')
        return ExprStmt(expr, tok.line)

    def for_loop(self):
        tok = self.next()
        self.expect('(')
        init = None
        if self.at_type():
            start = self.peek()
            base, const, static, noreturn = self.specifiers()
            if static or noreturn or base[0] == 'void':
                raise _error(start, "a for loop's variable is a plain int")
            init = self.declarators(base, const, False, start)
        elif not self.is_at(';'):
            init = self.expression()
            self.expect(';')
        else:
            self.next()
        test = None
        if not self.is_at(';'):
            test = self.expression()
        self.expect(';')
        step = None
        if not self.is_at(')'):
            step = self.expression()
        self.expect(')')
        return For(init, test, step, self.body(), tok.line)

    def switch(self):
        tok = self.next()
        self.expect('(')
        value = self.expression()
        self.expect(')')
        groups = self.nested(self.switch_groups)
        return Switch(value, groups, tok.line)

    def switch_groups(self):
        opener = self.expect('{')
        groups = []
        while not self.is_at('}'):
            if self.peek().kind == 'end':
                raise _error(opener, "{ is never closed with }")
            labels = []
            first = self.peek()
            while self.is_at('case') or self.is_at('default'):
                label = self.next()
                if label.text == 'case':
                    labels.append(self.expression(assignment=False,
                                                  conditional_only=True))
                else:
                    labels.append(None)
                self.expect(':')
            if not labels:
                raise _error(first, "a switch holds case and default "
                                    "labels, each followed by statements")
            items = []
            while not (self.is_at('case') or self.is_at('default')
                       or self.is_at('}')):
                if self.peek().kind == 'end':
                    raise _error(opener, "{ is never closed with }")
                items.extend(self.block_item())
            groups.append(Group(labels, items, first.line))
        self.next()
        return groups

    # -- expressions, by precedence

    def expression(self, assignment=False, conditional_only=False):
        """A full expression, or one without commas (`assignment`), or one
        without commas and assignments (`conditional_only`)."""
        if conditional_only:
            return self.conditional()
        left = self.assignment()
        if assignment:
            return left
        while self.is_at(','):
            comma = self.next()
            right = self.assignment()
            left = self.over(Comma(left, right, comma.line, comma.macro),
                             left, right)
        return left

    ASSIGN_OPS = ('=', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=',
                  '<<=', '>>=')

    def assignment(self):
        left = self.conditional()
        tok = self.peek()
        if tok.kind == 'punct' and tok.text in self.ASSIGN_OPS:
            self.next()
            right = self.nested(self.assignment)
            return self.over(
                Assign(tok.text, left, right, tok.line, tok.macro),
                left, right)
        return left

    def conditional(self):
        test = self.binary(0)
        if self.is_at('?'):
            tok = self.next()
            yes = self.nested(self.expression)
            self.expect(':')
            no = self.nested(self.conditional)
            return self.over(Cond(test, yes, no, tok.line, tok.macro),
                             test, yes, no)
        return test

    # how tightly each operator binds, the loosest 0
    LEVELS = {op: level for level, ops in enumerate((
        ('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='),
        ('<', '>', '<=', '>='), ('<<', '>>'), ('+', '-'), ('*', '/', '%')))
        for op in ops}

    def binary(self, least):
        """Operations that bind at least so tightly, the left one first."""
        left = self.unary()
        while True:
            tok = self.peek()
            level = self.LEVELS.get(tok.text) if tok.kind == 'punct' else None
            if level is None or level < least:
                return left
            self.next()
            right = self.binary(level + 1)
            left = self.over(Binary(tok.text, left, right, tok.line,
                                    tok.macro), left, right)

    def unary(self):
        tok = self.peek()
        if tok.kind == 'punct':
            if tok.text in ('-', '+', '!', '~', '*', '&'):
                self.next()
                operand = self.nested(self.unary)
                if tok.text == '-' and isinstance(operand, Num):
                    return Num(-operand.value, tok.line, tok.macro)
                return self.over(Unary(tok.text, operand, tok.line, tok.macro),
                                 operand)
            if tok.text in ('++', '--'):
                self.next()
                operand = self.nested(self.unary)
                return self.over(Unary('pre' + tok.text, operand, tok.line,
                                       tok.macro), operand)
            if tok.text == '(' and self.peek(1).kind == 'name' and (
                    self.peek(1).text in ('int', 'bool', 'struct', 'const')
                    or self.peek(1).text in UNSUPPORTED):
                raise _error(tok, "casts are not supported; every value is "
                                  "a cell")
        if tok.kind == 'name' and tok.text == 'sizeof':
            raise _error(tok, UNSUPPORTED['sizeof'])
        return self.postfix(self.primary())

    def postfix(self, node):
        while True:
            tok = self.peek()
            if tok.kind != 'punct':
                return node
            if tok.text == '[':
                self.next()
                index = self.nested(self.expression)
                self.expect(']')
                node = self.over(Index(node, index, tok.line, tok.macro),
                                 node, index)
            elif tok.text == '(':
                if not isinstance(node, Name):
                    raise _error(tok, "only a function's name can be called")
                self.next()
                args = []
                if not self.is_at(')'):
                    while True:
                        args.append(self.nested(self.assignment))
                        if not self.accept(','):
                            break
                self.expect(')')
                node = self.over(Call(node.name, args, node.line, node.macro),
                                 node, *args)
            elif tok.text in ('.', '->'):
                self.next()
                field = self.name('a field name')
                node = self.over(Field(node, field.text, tok.text == '->',
                                       tok.line, tok.macro), node)
            elif tok.text in ('++', '--'):
                self.next()
                node = self.over(Unary('post' + tok.text, node, tok.line,
                                       tok.macro), node)
            else:
                return node

    def primary(self):
        tok = self.next()
        if tok.kind == 'number':
            value = number_value(tok.text, tok.line)
            if value is None:
                raise _error(tok, f"{tok.text} does not fit a cell "
                                  f"({CELL_MIN} to {CELL_MAX})")
            return Num(value, tok.line, tok.macro)
        if tok.kind == 'char':
            return Num(char_value(tok.text, tok.line), tok.line, tok.macro)
        if tok.kind == 'string':
            return Str(tok.text[1:-1], tok.line, tok.macro)
        if tok.kind == 'name':
            if tok.text in UNSUPPORTED:
                raise _error(tok, UNSUPPORTED[tok.text])
            if tok.text in KEYWORDS:
                raise _error(tok, f"unexpected {tok.text}")
            return Name(tok.text, tok.line, tok.macro)
        if tok.kind == 'punct' and tok.text == '(':
            inner = self.nested(self.expression)
            self.expect(')')
            return inner
        raise self.unexpected(tok)


# ------------------------------------------------------------ the machine

# the stack effect of every machine word the compiler emits, as (cells
# taken, cells left), for the static check that no expression goes deeper
# than the data stack. The machine itself does not consult this
EFFECTS = {
    'dup': (1, 2), 'drop': (1, 0), 'swap': (2, 2), 'over': (2, 3),
    'rot': (3, 3), 'nip': (2, 1), 'tuck': (2, 3), '2dup': (2, 4),
    '2drop': (2, 0), '2swap': (4, 4),
    '+': (2, 1), '-': (2, 1), '*': (2, 1), '/': (2, 1), 'mod': (2, 1),
    'and': (2, 1), 'or': (2, 1), 'xor': (2, 1), 'min': (2, 1), 'max': (2, 1),
    '=': (2, 1), '<>': (2, 1), '<': (2, 1), '>': (2, 1),
    '1+': (1, 1), '1-': (1, 1), 'negate': (1, 1), 'abs': (1, 1),
    'sign': (1, 1), 'invert': (1, 1), '0=': (1, 1), '0<': (1, 1),
    '@': (1, 1), '!': (2, 0),
    'if': (1, 0), 'else': (0, 0), 'then': (0, 0), 'begin': (0, 0),
    'until': (1, 0), 'again': (0, 0), 'while': (1, 0), 'repeat': (0, 0),
    'exit': (0, 0), 'halt': (0, 0),
    'pos': (0, 2), 'health': (0, 1), 'energy': (0, 1), 'flag?': (0, 1),
    'me': (0, 1), 'turn': (0, 1), 'extent': (0, 2), 'dist': (2, 1),
    'my-flag': (0, 2), 'enemy-flag': (0, 2), 'contact': (0, 4),
    'map': (2, 2), 'enemy-at': (2, 2), 'nearest-friend': (0, 3),
    'nearest-enemy': (0, 3), 'nearest-unknown': (0, 3),
    'say': (3, 0), 'recv': (0, 4), 'flush': (0, 0), 'move': (1, 0),
    'hold': (0, 0), 'sleep': (1, 0),
}

# the functions of unit.h that are one word of the machine each, by the
# word. Their types come from the header's prototypes; `has_flag` and the
# `ok` of `recv` answer the machine's flag, which a bool is given as 1
BUILTINS = {
    'pos': 'pos', 'health': 'health', 'energy': 'energy',
    'has_flag': 'flag?', 'me': 'me', 'turn': 'turn', 'extent': 'extent',
    'dist': 'dist', 'my_flag': 'my-flag', 'enemy_flag': 'enemy-flag',
    'contact': 'contact', 'map': 'map', 'enemy_at': 'enemy-at',
    'nearest_friend': 'nearest-friend', 'nearest_enemy': 'nearest-enemy',
    'nearest_unknown': 'nearest-unknown', 'say': 'say', 'recv': 'recv',
    'flush': 'flush', 'move': 'move', 'hold': 'hold', 'sleep': 'sleep',
    'halt': 'halt', 'abs': 'abs', 'sign': 'sign', 'min': 'min', 'max': 'max',
}

_NUMBER = re.compile(r'^-?\d+$')

# how wide a line of machine code is let grow before the words of a source
# line continue on the next
_WIDTH = 72


class _Struct:
    def __init__(self, name, fields, size, line, depth):
        self.name = name
        self.fields = fields      # name -> (type, offset), in order
        self.size = size
        self.line = line
        self.depth = depth        # how many structs deep it goes


class _Var:
    """A variable: a global, a parameter, a local, a static, or a const
    that stands for a number."""

    def __init__(self, name, type_, forth, address, line, func=None,
                 const=None):
        self.name = name
        self.type = type_
        self.forth = forth        # the machine's name for its cell or block
        self.leaves = {}          # a struct's field path -> cell name
        self.address = address
        self.line = line
        self.func = func
        self.const = const        # the value of a const, or None


class _Func:
    def __init__(self, decl):
        self.name = decl.name
        self.ret = decl.ret
        self.params = decl.params
        self.line = decl.line
        self.noreturn = decl.noreturn
        self.body = None
        self.forth = None
        self.builtin = BUILTINS.get(decl.name)
        self.need = 0             # the deepest the data stack gets in it
        self.chain = []           # the longest chain of calls beneath it
        self.callees = {}         # name -> line of the first call
        self.is_main = decl.name == 'main'



class _Place:
    """Where a value lives, for reading and writing it.

    `static`: a variable or a field of one, whose cells the machine knows by
    name; `dynamic`: an address the code computes, with `emit` to put it on
    the stack and `pure` saying it may be computed again without a side
    effect showing; `const`: a number a const stands for.
    """

    def __init__(self, kind, type_, var=None, path='', emit=None, pure=True,
                 value=None):
        self.kind = kind
        self.type = type_
        self.var = var            # static: the variable
        self.path = path          # static: the field path inside it, or ''
        self.emit = emit          # dynamic: puts the address on the stack
        self.pure = pure          # dynamic: whether emit may run twice
        self.value = value        # const: the number


class _Construct:
    """A loop or a switch being lowered: what `break` and `continue` leave,
    through a flag cell when they must."""

    def __init__(self, kind, line):
        self.kind = kind          # 'loop' or 'switch'
        self.line = line
        self.flag = None          # the flag cell's name, once one is needed


def _jumps(stmt):
    """The breaks and continues in a statement that leave it: a set of
    'break' and 'continue'. An inner loop keeps both; an inner switch keeps
    its breaks and lets a continue through."""
    if isinstance(stmt, Break):
        return {'break'}
    if isinstance(stmt, Continue):
        return {'continue'}
    if isinstance(stmt, Block):
        found = set()
        for item in stmt.items:
            if not isinstance(item, Decl):
                found |= _jumps(item)
        return found
    if isinstance(stmt, If):
        found = _jumps(stmt.then)
        if stmt.otherwise is not None:
            found |= _jumps(stmt.otherwise)
        return found
    if isinstance(stmt, (While, DoWhile, For)):
        return set()
    if isinstance(stmt, Switch):
        found = set()
        for group in stmt.groups:
            for item in group.items:
                if not isinstance(item, Decl):
                    found |= _jumps(item)
        return found - {'break'}
    return set()


def _group_jumps(items):
    found = set()
    for item in items:
        if not isinstance(item, Decl):
            found |= _jumps(item)
    return found


class Compiled:
    """What a program compiles to: the machine code, the map from its lines
    to the source's, the compiled `Program`, and the listing a player
    reads."""

    def __init__(self, source, machine, line_map, program, symbols, functions,
                 lines, cells):
        self.source = source
        self.machine = machine
        self.line_map = line_map
        self.program = program
        self.symbols = symbols
        self.functions = functions
        self.lines = lines
        self.cells = cells

    @property
    def ticks(self):
        """What a straight run through main costs."""
        return self.program.ticks


class _Compiler:
    """One compilation of one program."""

    def __init__(self, source):
        self.source = source if source is not None else ''
        self.structs = {}
        self.globals = {}          # name -> _Var
        self.functions = {}        # name -> _Func
        self.used_names = set()    # machine names taken, lowercased
        self.tries = {}            # name -> the number last put after it
        self.cells = []            # (forth, size, line) in address order
        self.address = 0
        self.overflow_line = None
        self.symbols = {}
        self.initialisers = []     # (forth, value, line) run once
        self.rows = []             # (kind, text, line) of the machine code
        self.counter = {}
        # the function being lowered
        self.func = None
        self.scopes = []
        self.constructs = []
        self.words = []
        self.emitted = 0           # how many words, in every function
        self.decls = []
        self.depth = 0
        self.branches = []
        self.loops = []
        self.main = None

    # ------------------------------------------------------------ types

    def size(self, t):
        if t[0] in ('int', 'bool', 'ptr'):
            return 1
        if t[0] == 'struct':
            return self.struct(t[1]).size
        if t[0] == 'array':
            return t[2] * self.size(t[1])
        if t[0] == 'string':
            return 0
        raise AssertionError(t)

    def struct(self, name, tok=None):
        found = self.structs.get(name)
        if found is None:
            raise ProgramError(tok.line if tok else 0,
                               f"struct {name} is not defined")
        return found

    def leaves(self, t):
        """The cells of a type as (suffix, leaf type) in order: ('', int)
        for a cell, ('x', int), ('y', int) for a point."""
        if t[0] == 'struct':
            out = []
            for fname, (ftype, _offset) in self.struct(t[1]).fields.items():
                for suffix, leaf in self.leaves(ftype):
                    out.append((fname if not suffix else f"{fname}.{suffix}",
                                leaf))
            return out
        return [('', t)]

    # ------------------------------------------------------------ names

    def machine_name(self, base):
        """A name the machine will take for `base`, unique after the
        machine lowercases it and clear of its own words."""
        name = base.lower()
        candidate = name
        # a number once passed over is never free again
        n = self.tries.get(name, 1)
        if n > 1:
            candidate = f"{name}.{n}"
        while (candidate in TICKS or candidate in CONSTANTS
               or _NUMBER.match(candidate) or candidate in self.used_names):
            n += 1
            candidate = f"{name}.{n}"
        self.tries[name] = n
        self.used_names.add(candidate)
        return candidate

    def fresh(self, kind):
        self.counter[kind] = self.counter.get(kind, 0) + 1
        return f"{kind}.{self.counter[kind]}"


    def new_cells(self, forth, size, line):
        """Cells for a machine name: declared among the globals, or with
        the function being lowered, in the order the machine will give them
        addresses. The symbol table keeps the name's address."""
        address = self.address
        self.address += size
        if self.address > MAX_CELLS:
            raise ProgramError(line, f"the program needs more than "
                                     f"{MAX_CELLS} cells of memory; the "
                                     f"machine has {MEMORY_CELLS}")
        if self.address > MEMORY_CELLS and self.overflow_line is None:
            self.overflow_line = line
        self.symbols[forth] = address
        text = (f"variable {forth}" if size == 1
                else f"create {forth} {size} allot")
        (self.decls if self.func is not None else self.rows).append(
            ('decl', text, line))
        return address

    def declare_var(self, name, t, line, qualified, func=None):
        """A variable's cells: one named cell per leaf of a struct, one
        block for an array, one cell otherwise."""
        if t[0] == 'struct':
            var = _Var(name, t, self.machine_name(qualified), None, line,
                       func)
            for suffix, _leaf in self.leaves(t):
                forth = self.machine_name(f"{var.forth}.{suffix}")
                address = self.new_cells(forth, 1, line)
                var.leaves[suffix] = forth
                if var.address is None:
                    var.address = address
            self.symbols[var.forth] = var.address
            return var
        forth = self.machine_name(qualified)
        address = self.new_cells(forth, self.size(t), line)
        return _Var(name, t, forth, address, line, func)

    def temp(self, kind):
        """A cell of the compiler's own, for a flag or an address."""
        name = self.fresh(kind)
        forth = self.machine_name(name)
        self.new_cells(forth, 1, self.func.line if self.func else 0)
        return forth

    # ----------------------------------------------------------- scopes

    def lookup(self, name, tok):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        var = self.globals.get(name)
        if var is not None:
            if var.line > tok.line:
                raise _error(tok, f"{name} is declared on line {var.line}, "
                                  f"after it is used; declare it first")
            return var
        return None

    def declare(self, var, tok):
        scope = self.scopes[-1]
        if var.name in scope:
            raise _error(tok, f"{var.name} is already declared on line "
                              f"{scope[var.name].line}")
        scope[var.name] = var

    # --------------------------------------------------------- constants

    def fold(self, e, strict=False):
        """The value of a constant expression, or None if it is not one.
        `strict` is C's integer constant expression: a const variable does
        not count, so that what we accept as an array's size or a case
        label a C compiler accepts too."""
        if isinstance(e, Num):
            return e.value
        if isinstance(e, Name):
            if strict:
                return None
            var = self.lookup(e.name, e) if self.scopes else \
                self.globals.get(e.name)
            if var is not None and var.const is not None:
                return var.const
            return None
        if isinstance(e, Unary):
            inner = self.fold(e.operand, strict)
            if inner is None:
                return None
            if e.op == '-':
                return wrap(-inner)
            if e.op == '+':
                return inner
            if e.op == '!':
                return 0 if inner else 1
            if e.op == '~':
                return wrap(~inner)
            return None
        if isinstance(e, Binary):
            if e.op in ('&&', '||'):
                left = self.fold(e.left, strict)
                if left is None:
                    return None
                if e.op == '&&' and not left:
                    return 0
                if e.op == '||' and left:
                    return 1
                right = self.fold(e.right, strict)
                if right is None:
                    return None
                return 1 if right else 0
            left = self.fold(e.left, strict)
            right = self.fold(e.right, strict)
            if left is None or right is None:
                return None
            return self.arithmetic(e.op, left, right, e)
        if isinstance(e, Cond):
            test = self.fold(e.test, strict)
            if test is None:
                return None
            return self.fold(e.yes if test else e.no, strict)
        return None

    def arithmetic(self, op, a, b, tok):
        """C's arithmetic on two cells, wrapped as the machine wraps."""
        if op == '+':
            return wrap(a + b)
        if op == '-':
            return wrap(a - b)
        if op == '*':
            return wrap(a * b)
        if op in ('/', '%'):
            if b == 0:
                raise _error(tok, "division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            return wrap(q if op == '/' else a - q * b)
        if op == '&':
            return wrap(a & b)
        if op == '|':
            return wrap(a | b)
        if op == '^':
            return wrap(a ^ b)
        if op in ('<<', '>>'):
            self.shift_amount(b, tok)
            if op == '<<':
                return wrap(a << b)
            return wrap(a >> b)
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
        raise AssertionError(op)

    @staticmethod
    def shift_amount(n, tok):
        if not 0 <= n < 32:
            raise _error(tok, f"a shift by {n} is not defined; shift by 0 "
                              f"to 31")

    # -------------------------------------------------------- emission

    def emit(self, text, line, pops=0, pushes=0):
        self.depth -= pops
        assert self.depth >= 0, (text, line)
        self.depth += pushes
        if self.depth > self.func.need:
            self.func.need = self.depth
            self.func.need_line = line
        self.emitted += 1
        if self.emitted > MAX_WORDS:
            raise ProgramError(line, f"the program comes to more than "
                                     f"{MAX_WORDS} words of machine code")
        self.words.append((text, line))

    def word(self, w, line):
        pops, pushes = EFFECTS[w]
        self.emit(w, line, pops, pushes)

    def lit(self, value, line):
        """A number, or a cell's name standing for its address."""
        self.emit(str(value), line, 0, 1)

    def offset(self, k, line):
        """Add a constant to the address on the stack."""
        if k == 0:
            return
        if k == 1:
            self.word('1+', line)
        else:
            self.lit(k, line)
            self.word('+', line)

    def drop(self, cells, line):
        while cells >= 2:
            self.word('2drop', line)
            cells -= 2
        if cells:
            self.word('drop', line)

    def begin_if(self, line):
        self.word('if', line)
        self.branches.append([self.depth, None])

    def begin_else(self, line):
        frame = self.branches[-1]
        frame[1] = self.depth
        self.depth = frame[0]
        self.word('else', line)

    def end_if(self, line):
        frame = self.branches.pop()
        if frame[1] is None:
            assert self.depth == frame[0], (self.depth, frame)
        else:
            assert self.depth == frame[1], (self.depth, frame)
        self.word('then', line)

    def begin_loop(self, line):
        self.word('begin', line)
        self.loops.append(self.depth)

    def end_loop(self, closer, line):
        self.word(closer, line)
        assert self.depth == self.loops.pop(), closer

    # -------------------------------------------------------- places

    def place(self, e):
        """Where an expression's value lives, or a refusal: a `_Place`."""
        if isinstance(e, Name):
            var = self.lookup(e.name, e)
            if var is None:
                if e.name in self.functions:
                    raise _error(e, f"{e.name} is a function; call it with "
                                    f"()")
                raise _error(e, self.undeclared(e.name))
            if var.const is not None:
                return _Place('const', var.type, value=var.const)
            return _Place('static', var.type, var=var)
        if isinstance(e, Field):
            if e.arrow:
                base_type = self.type_of(e.base)
                if base_type[0] != 'ptr' or base_type[1][0] != 'struct':
                    raise _error(e, f"-> needs a pointer to a struct on its "
                                    f"left, not {spell(base_type)}")
                struct = self.struct(base_type[1][1], e)
                ftype, off = self.field(struct, e.field, e)
                pure = self.pure(e.base)

                def emit(e=e, off=off):
                    self.value(e.base)
                    self.offset(off, e.line)
                return _Place('dynamic', ftype, emit=emit, pure=pure)
            base = self.place(e.base)
            if base.type[0] != 'struct':
                raise _error(e, f". needs a struct on its left, not "
                                f"{spell(base.type)}")
            struct = self.struct(base.type[1], e)
            ftype, off = self.field(struct, e.field, e)
            if base.kind == 'static':
                path = e.field if not base.path else f"{base.path}.{e.field}"
                return _Place('static', ftype, var=base.var, path=path)
            if base.kind == 'const':
                raise _error(e, "a const is a number, not a struct")

            def emit(base=base, off=off, line=e.line):
                base.emit()
                self.offset(off, line)
            return _Place('dynamic', ftype, emit=emit, pure=base.pure)
        if isinstance(e, Index):
            base_type = self.type_of(e.base)
            if isinstance(e.base, Name):
                var = self.lookup(e.base.name, e.base)
                if var is not None and var.type[0] == 'array':
                    base_type = var.type
            if base_type[0] == 'array':
                elem = base_type[1]
                count = base_type[2]
            elif base_type[0] == 'ptr':
                elem = base_type[1]
                count = None
            else:
                raise _error(e, f"[] needs an array or a pointer on its left, "
                                f"not {spell(base_type)}")
            if elem[0] == 'string':
                raise _error(e, "a string cannot be indexed")
            size = self.size(elem)
            index = self.fold(e.index)
            if index is not None and count is not None and \
                    not 0 <= index < count:
                name = e.base.name if isinstance(e.base, Name) else 'the array'
                raise _error(e, f"index {index} is out of range for "
                                f"{name}[{count}]")
            if index is not None and not (
                    CELL_MIN <= index * size <= CELL_MAX):
                raise _error(e, f"index {index} is further than the machine "
                                f"can count")
            pure = self.pure(e.base) and self.pure(e.index)

            def emit(e=e, index=index, size=size):
                self.value(e.base)          # an array decays to its address
                if index is not None:
                    self.offset(index * size, e.line)
                    return
                self.value_as(e.index, INT, "an index")
                if size > 1:
                    self.lit(size, e.line)
                    self.word('*', e.line)
                self.word('+', e.line)
            return _Place('dynamic', elem, emit=emit, pure=pure)
        if isinstance(e, Unary) and e.op == '*':
            target = self.type_of(e.operand)
            if target[0] != 'ptr':
                raise _error(e, f"* needs a pointer, not {spell(target)}")
            if target[1][0] == 'string':
                raise _error(e, "a string cannot be read")
            pure = self.pure(e.operand)

            def emit(e=e):
                self.value(e.operand)
            return _Place('dynamic', target[1], emit=emit, pure=pure)
        raise _error(e, "this is a value, not a variable: it cannot be "
                        "assigned to or have its address taken")

    def field(self, struct, name, tok):
        found = struct.fields.get(name)
        if found is None:
            raise _error(tok, f"struct {struct.name} has no field {name}")
        return found

    def undeclared(self, name):
        if name in BUILTINS:
            return (f"{name} is not declared; did you forget "
                    f"#include <unit.h>?")
        return f"{name} is not declared"

    def settle(self, place, line):
        """A dynamic place whose address has a side effect, computed once
        into a cell of the compiler's: the same place, now pure."""
        if place.kind != 'dynamic' or place.pure:
            return place
        place.emit()
        cell = self.temp('addr')
        self.lit(cell, line)
        self.word('!', line)

        def emit(cell=cell, line=line):
            self.lit(cell, line)
            self.word('@', line)
        return _Place('dynamic', place.type, emit=emit, pure=True)

    def static_leaves(self, place):
        """The cells of a static place, as (machine name, leaf type)."""
        var = place.var
        if var.type[0] != 'struct':
            return [(var.forth, var.type)]
        out = []
        for suffix, leaf in self.leaves(place.type):
            path = (place.path if not suffix else
                    f"{place.path}.{suffix}" if place.path else suffix)
            out.append((var.leaves[path], leaf))
        return out

    def read(self, place, line):
        """Push a place's value: its cells in order, the last on top."""
        if place.kind == 'const':
            self.lit(place.value, line)
            return place.type
        if place.kind == 'static':
            if place.type[0] == 'array':
                self.lit(place.var.forth, line)
                return ('ptr', place.type[1])
            for forth, _leaf in self.static_leaves(place):
                self.lit(forth, line)
                self.word('@', line)
            return place.type
        if place.type[0] == 'array':
            place.emit()
            return ('ptr', place.type[1])
        cells = self.size(place.type)
        if cells == 1:
            place.emit()
            self.word('@', line)
            return place.type
        place = self.settle(place, line)
        for k in range(cells):
            place.emit()
            self.offset(k, line)
            self.word('@', line)
        return place.type

    def write(self, place, line):
        """Pop a value of the place's type into it."""
        if place.kind == 'const':
            raise ProgramError(line, "a const cannot be assigned to")
        if place.type[0] == 'array':
            raise ProgramError(line, "an array cannot be assigned to whole; "
                                     "assign its elements")
        if place.kind == 'static':
            for forth, _leaf in reversed(self.static_leaves(place)):
                self.lit(forth, line)
                self.word('!', line)
            return
        cells = self.size(place.type)
        if cells == 1:
            place.emit()
            self.word('!', line)
            return
        place = self.settle(place, line)
        for k in reversed(range(cells)):
            place.emit()
            self.offset(k, line)
            self.word('!', line)

    def address_of(self, e):
        """Push the address of a place, for `&`."""
        place = self.place(e)
        if place.kind == 'const':
            raise _error(e, "a const is a number and has no address")
        if place.type[0] == 'array':
            raise _error(e, "take the address of an element, as &a[0], or "
                            "use the array's name, which is its address")
        if place.kind == 'static':
            self.lit(self.static_leaves(place)[0][0], e.line)
        else:
            place.emit()
        return ('ptr', place.type)

    @staticmethod
    def pure(e):
        """Whether evaluating an expression twice shows: it has no call, no
        assignment and no ++ or --."""
        if isinstance(e, (Num, Str, Name)):
            return True
        if isinstance(e, Unary):
            return e.op in ('-', '+', '!', '~', '*', '&') and \
                _Compiler.pure(e.operand)
        if isinstance(e, Binary):
            return _Compiler.pure(e.left) and _Compiler.pure(e.right)
        if isinstance(e, Cond):
            return all(_Compiler.pure(x) for x in (e.test, e.yes, e.no))
        if isinstance(e, Index):
            return _Compiler.pure(e.base) and _Compiler.pure(e.index)
        if isinstance(e, Field):
            return _Compiler.pure(e.base)
        return False

    # ------------------------------------------------------- types of

    def type_of(self, e):
        """The type of an expression without emitting it."""
        if isinstance(e, Num):
            return INT
        if isinstance(e, Str):
            return STRING
        if isinstance(e, Name):
            var = self.lookup(e.name, e)
            if var is None:
                if e.name in self.functions:
                    raise _error(e, f"{e.name} is a function; call it with ()")
                raise _error(e, self.undeclared(e.name))
            if var.type[0] == 'array':
                return ('ptr', var.type[1])
            return var.type
        if isinstance(e, Unary):
            if e.op in ('-', '+', '~'):
                return INT
            if e.op == '!':
                return BOOL
            if e.op == '*':
                target = self.type_of(e.operand)
                if target[0] != 'ptr':
                    raise _error(e, f"* needs a pointer, not {spell(target)}")
                return target[1]
            if e.op == '&':
                return ('ptr', self.place(e.operand).type)
            return self.place(e.operand).type
        if isinstance(e, Binary):
            if e.op in ('==', '!=', '<', '>', '<=', '>=', '&&', '||'):
                return BOOL
            left = self.type_of(e.left)
            right = self.type_of(e.right)
            if e.op in ('+', '-') and left[0] == 'ptr':
                return left if right[0] != 'ptr' else INT
            if e.op == '+' and right[0] == 'ptr':
                return right
            return INT
        if isinstance(e, Assign):
            return self.place(e.target).type
        if isinstance(e, Cond):
            return self.unify(self.type_of(e.yes), self.type_of(e.no), e)
        if isinstance(e, Call):
            return self.callee(e).ret
        if isinstance(e, (Index, Field)):
            if isinstance(e, Field) and not e.arrow and \
                    not self.is_place(e.base):
                base = self.type_of(e.base)
                if base[0] != 'struct':
                    raise _error(e, f". needs a struct on its left, not "
                                    f"{spell(base)}")
                return self.field(self.struct(base[1], e), e.field, e)[0]
            t = self.place(e).type
            return ('ptr', t[1]) if t[0] == 'array' else t
        if isinstance(e, Comma):
            return self.type_of(e.right)
        raise _error(e, "an initialiser list belongs in a declaration")

    @staticmethod
    def is_place(e):
        return isinstance(e, (Name, Index, Field)) or (
            isinstance(e, Unary) and e.op == '*')

    def unify(self, a, b, tok):
        if a == b:
            return a
        if is_number(a) and is_number(b):
            return INT
        raise _error(tok, f"the two sides have different types, "
                          f"{spell(a)} and {spell(b)}")

    def callee(self, call):
        for scope in reversed(self.scopes):
            if call.name in scope:
                raise _error(call, f"{call.name} is a variable here, not a "
                                   f"function")
        func = self.functions.get(call.name)
        if func is None:
            raise _error(call, self.undeclared(call.name))
        if func.line > call.line and func.builtin is None:
            raise _error(call, f"{call.name} is declared on line "
                               f"{func.line}, after it is called; declare "
                               f"it first")
        return func

    # ------------------------------------------------------ expressions

    def coerce(self, have, want, tok, what):
        """Make a value of type `have` on the stack one of type `want`, or
        refuse: the one conversion is an int to a bool, which C makes 0
        or 1."""
        if have == want:
            return
        if want == BOOL and have == INT:
            self.word('0=', tok.line)
            self.word('1+', tok.line)
            return
        if want == INT and have == BOOL:
            return
        raise _error(tok, f"{what} needs {spell(want)}, not {spell(have)}")

    def value_as(self, e, want, what):
        have = self.value(e)
        self.coerce(have, want, e, what)

    def value(self, e, used=True):
        """Emit an expression, leaving its value on the stack: one cell for
        an int, a bool or a pointer, a struct's cells in order. Returns its
        type. `used` is False for an expression statement, whose assignment
        or ++ need not keep a copy of the value."""
        folded = self.fold(e) if not isinstance(e, Num) else None
        if folded is not None and not isinstance(e, (Assign, Call, Comma)):
            self.check_cell(folded, e)
            self.lit(folded, e.line)
            return BOOL if isinstance(e, Binary) and e.op in (
                '==', '!=', '<', '>', '<=', '>=', '&&', '||') or (
                isinstance(e, Unary) and e.op == '!') else INT
        if isinstance(e, Num):
            self.check_cell(e.value, e)
            self.lit(e.value, e.line)
            return INT
        if isinstance(e, Str):
            raise _error(e, "a string can only be the recipient of say")
        if isinstance(e, Name):
            return self.read(self.place(e), e.line)
        if isinstance(e, Unary):
            return self.unary(e, used)
        if isinstance(e, Binary):
            return self.binary(e)
        if isinstance(e, Assign):
            return self.assign(e, used)
        if isinstance(e, Cond):
            self.condition(e.test)
            self.begin_if(e.line)
            yes = self.value(e.yes)
            if yes[0] == 'void':
                raise _error(e, "the branches of ?: need values")
            self.begin_else(e.line)
            both = self.unify(yes, self.value(e.no), e)
            self.end_if(e.line)
            return both
        if isinstance(e, Call):
            return self.call(e, condition=False)
        if isinstance(e, Field) and not e.arrow and not self.is_place(e.base):
            # a field of a struct that is a value, such as a sensor's
            # answer: the other fields are dropped around it
            base = self.value(e.base)
            if base[0] != 'struct':
                raise _error(e, f". needs a struct on its left, not "
                                f"{spell(base)}")
            struct = self.struct(base[1], e)
            ftype, off = self.field(struct, e.field, e)
            size = self.size(ftype)
            above = struct.size - off - size
            for _ in range(above):
                self.word('drop', e.line)
            if size != 1:
                raise _error(e, "a struct field of a value that is not a "
                                "variable must be an int or a bool; put the "
                                "value in a variable first")
            for _ in range(off):
                self.word('nip', e.line)
            return ftype
        if isinstance(e, (Index, Field)):
            return self.read(self.place(e), e.line)
        if isinstance(e, Comma):
            self.discard(e.left, e.line)
            return self.value(e.right, used)
        raise _error(e, "an initialiser list belongs in a declaration")

    def check_cell(self, value, tok):
        if not CELL_MIN <= value <= CELL_MAX:
            raise _error(tok, f"{value} does not fit a cell ({CELL_MIN} to "
                              f"{CELL_MAX})")

    def unary(self, e, used):
        if e.op == '-':
            t = self.value(e.operand)
            self.number(t, e, "-")
            self.word('negate', e.line)
            return INT
        if e.op == '+':
            t = self.value(e.operand)
            self.number(t, e, "+")
            return INT
        if e.op == '!':
            self.condition(e.operand)
            self.word('0=', e.line)
            self.word('negate', e.line)
            return BOOL
        if e.op == '~':
            t = self.value(e.operand)
            self.number(t, e, "~")
            self.word('invert', e.line)
            return INT
        if e.op == '*':
            return self.read(self.place(e), e.line)
        if e.op == '&':
            return self.address_of(e.operand)
        # ++ and --
        place = self.place(e.operand)
        if place.kind == 'const':
            raise _error(e, "a const cannot be changed")
        if not is_cell(place.type) or place.type == BOOL:
            raise _error(e, f"{e.op[-2:]} needs an int or a pointer, not "
                            f"{spell(place.type)}")
        step = self.size(place.type[1]) if place.type[0] == 'ptr' else 1
        place = self.settle(place, e.line)
        self.read(place, e.line)
        if used and e.op.startswith('post'):
            self.word('dup', e.line)
        if step == 1:
            self.word('1+' if e.op.endswith('++') else '1-', e.line)
        else:
            self.lit(step, e.line)
            self.word('+' if e.op.endswith('++') else '-', e.line)
        if used and e.op.startswith('pre'):
            self.word('dup', e.line)
        self.write(place, e.line)
        return place.type

    def number(self, t, tok, what):
        if not is_number(t):
            raise _error(tok, f"{what} needs an int, not {spell(t)}")

    COMPARE = {'==': ('=',), '!=': ('<>',), '<': ('<',), '>': ('>',),
               '<=': ('>', '0='), '>=': ('<', '0=')}
    ARITH = {'+': '+', '-': '-', '*': '*', '/': '/', '%': 'mod', '&': 'and',
             '|': 'or', '^': 'xor'}

    def binary(self, e):
        if e.op in self.COMPARE:
            self.compare(e)
            self.word('negate', e.line)
            return BOOL
        if e.op in ('&&', '||'):
            self.condition(e.left)
            self.begin_if(e.line)
            if e.op == '&&':
                self.truth(e.right)
            else:
                self.lit(1, e.line)
            self.begin_else(e.line)
            if e.op == '&&':
                self.lit(0, e.line)
            else:
                self.truth(e.right)
            self.end_if(e.line)
            return BOOL
        if e.op in ('<<', '>>'):
            n = self.fold(e.right)
            if n is None:
                raise _error(e, f"a shift must be by a constant amount; "
                                f"{e.op} by a variable is not supported")
            self.shift_amount(n, e)
            t = self.value(e.left)
            self.number(t, e, e.op)
            if n == 0:
                return INT
            if e.op == '<<':
                self.lit(wrap(1 << n), e.line)
                self.word('*', e.line)
                return INT
            if n == 31:
                self.word('0<', e.line)
                return INT
            # an arithmetic shift right, exact for negative numbers:
            # (x - (2^n - 1)) / 2^n rounds toward zero to floor(x / 2^n)
            self.word('dup', e.line)
            self.word('0<', e.line)
            self.begin_if(e.line)
            self.lit((1 << n) - 1, e.line)
            self.word('-', e.line)
            self.end_if(e.line)
            self.lit(1 << n, e.line)
            self.word('/', e.line)
            return INT
        if e.op in ('/', '%'):
            divisor = self.fold(e.right)
            if divisor == 0:
                raise _error(e, "division by zero")
        left = self.value(e.left)
        if left[0] == 'ptr' and e.op in ('+', '-'):
            return self.pointer_arithmetic(e, left)
        if e.op == '+' and left[0] != 'ptr' and \
                self.type_of(e.right)[0] == 'ptr':
            self.number(left, e, e.op)
            right = self.value(e.right)
            size = self.size(right[1])
            if size > 1:
                self.word('swap', e.line)
                self.lit(size, e.line)
                self.word('*', e.line)
                self.word('+', e.line)
            else:
                self.word('+', e.line)
            return right
        self.number(left, e, e.op)
        right = self.value(e.right)
        self.number(right, e, e.op)
        self.word(self.ARITH[e.op], e.line)
        return INT

    def pointer_arithmetic(self, e, left):
        """`p + n`, `p - n` count cells of what p points at; `p - q` is how
        many lie between."""
        size = self.size(left[1])
        right = self.value(e.right)
        if right[0] == 'ptr':
            if e.op != '-' or right != left:
                raise _error(e, "two pointers can only be subtracted, and "
                                "must point at the same type")
            self.word('-', e.line)
            if size > 1:
                self.lit(size, e.line)
                self.word('/', e.line)
            return INT
        self.number(right, e, e.op)
        if size > 1:
            self.lit(size, e.line)
            self.word('*', e.line)
        self.word(self.ARITH[e.op], e.line)
        return left

    def compare(self, e):
        """Emit a comparison, leaving the machine's flag (-1 or 0)."""
        left = self.value(e.left)
        right = self.value(e.right)
        if left[0] == 'struct' or right[0] == 'struct':
            raise _error(e, "structs cannot be compared; compare their "
                            "fields")
        for side in (left, right):
            if side[0] == 'void':
                raise _error(e, f"{e.op} needs an int, not void")
        if (left[0] == 'ptr') != (right[0] == 'ptr'):
            raise _error(e, "a pointer can only be compared with a pointer")
        for w in self.COMPARE[e.op]:
            self.word(w, e.line)

    def truth(self, e):
        """Emit an expression as a bool value: 1 or 0."""
        t = self.value(e)
        if t == BOOL:
            return
        if t[0] not in ('int', 'ptr'):
            raise _error(e, f"a condition needs an int, not {spell(t)}")
        self.word('0=', e.line)
        self.word('1+', e.line)

    def condition(self, e):
        """Emit an expression as the machine tests it: one cell, nonzero
        for true. Nothing is spent making it 1 where C does not need one."""
        folded = self.fold(e)
        if folded is not None:
            self.lit('true' if folded else 'false', e.line)
            return
        if isinstance(e, Binary) and e.op in self.COMPARE:
            self.compare(e)
            return
        if isinstance(e, Binary) and e.op in ('&&', '||'):
            self.condition(e.left)
            self.begin_if(e.line)
            if e.op == '&&':
                self.condition(e.right)
            else:
                self.lit('true', e.line)
            self.begin_else(e.line)
            if e.op == '&&':
                self.lit(0, e.line)
            else:
                self.condition(e.right)
            self.end_if(e.line)
            return
        if isinstance(e, Unary) and e.op == '!':
            self.condition(e.operand)
            self.word('0=', e.line)
            return
        if isinstance(e, Call) and e.name == 'has_flag' and \
                self.callee(e).builtin:
            self.call(e, condition=True)
            return
        t = self.value(e)
        if t[0] not in ('int', 'bool', 'ptr'):
            raise _error(e, f"a condition needs an int, not {spell(t)}")

    def assign(self, e, used):
        place = self.place(e.target)
        if place.kind == 'const':
            raise _error(e, "a const cannot be assigned to")
        if place.type[0] == 'array':
            raise _error(e, "an array cannot be assigned to whole; assign "
                            "its elements")
        if e.op == '=':
            if place.type[0] == 'struct':
                if used:
                    raise _error(e, "a struct assignment is a statement, not "
                                    "a value")
                have = self.value(e.value)
                if have != place.type:
                    raise _error(e, f"cannot assign {spell(have)} to "
                                    f"{spell(place.type)}")
                self.write(place, e.line)
                return place.type
            have = self.value(e.value)
            self.coerce(have, place.type, e, "the assignment")
            if used:
                self.word('dup', e.line)
            self.write(place, e.line)
            return place.type
        # a compound assignment: read, do, write
        if not is_cell(place.type):
            raise _error(e, f"{e.op} needs an int, not {spell(place.type)}")
        op = e.op[:-1]
        place = self.settle(place, e.line)
        self.read(place, e.line)
        if place.type[0] == 'ptr':
            if op not in ('+', '-'):
                raise _error(e, f"{e.op} does not apply to a pointer")
            self.pointer_arithmetic(
                Binary(op, e.target, e.value, e.line, e.macro), place.type)
        elif op in ('<<', '>>'):
            n = self.fold(e.value)
            if n is None:
                raise _error(e, "a shift must be by a constant amount")
            self.shift_amount(n, e)
            # the value is already on the stack: shift it in place
            if n:
                if op == '<<':
                    self.lit(wrap(1 << n), e.line)
                    self.word('*', e.line)
                elif n == 31:
                    self.word('0<', e.line)
                else:
                    self.word('dup', e.line)
                    self.word('0<', e.line)
                    self.begin_if(e.line)
                    self.lit((1 << n) - 1, e.line)
                    self.word('-', e.line)
                    self.end_if(e.line)
                    self.lit(1 << n, e.line)
                    self.word('/', e.line)
        else:
            if op in ('/', '%') and self.fold(e.value) == 0:
                raise _error(e, "division by zero")
            right = self.value(e.value)
            self.number(right, e, e.op)
            self.word(self.ARITH[op], e.line)
        if place.type[0] != 'ptr':
            self.coerce(INT, place.type, e, "the assignment")
        if used:
            self.word('dup', e.line)
        self.write(place, e.line)
        return place.type

    def call(self, e, condition):
        func = self.callee(e)
        if func.is_main:
            raise _error(e, "main cannot be called; it runs every turn")
        if len(e.args) != len(func.params):
            raise _error(e, f"{func.name} takes {len(func.params)} "
                            f"argument(s), not {len(e.args)}")
        if func.body is None and func.builtin is None:
            raise _error(e, f"{func.name} is declared on line {func.line} "
                            f"but never defined")
        recipient = None
        for arg, (ptype, pname, _line) in zip(e.args, func.params):
            if ptype == STRING:
                if not isinstance(arg, Str):
                    raise _error(arg, f"the recipient of {func.name} must be "
                                      f"a name in quotes: a unit's name, or "
                                      f"\"all\"")
                # a ( would open a comment in the machine code
                if not re.match(r'^\S+$', arg.text) or arg.text == '(':
                    raise _error(arg, "the recipient must be a unit's name, "
                                      "or \"all\", with no spaces")
                recipient = arg.text
                continue
            if isinstance(arg, Str):
                raise _error(arg, "a string can only be the recipient of say")
            have = self.value(arg)
            if ptype[0] == 'ptr' and have[0] == 'ptr':
                if have != ptype:
                    raise _error(arg, f"{func.name} wants {spell(ptype)}, "
                                      f"not {spell(have)}")
                continue
            self.coerce(have, ptype, arg, f"the argument {pname} of "
                                          f"{func.name}")
        if func.builtin is not None:
            word = func.builtin
            pops, pushes = EFFECTS[word]
            text = f"{word} {recipient}" if word == 'say' else word
            self.emit(text, e.line, pops, pushes)
            if func.name == 'has_flag' and not condition:
                self.word('negate', e.line)
            if func.name == 'recv':
                self.word('negate', e.line)
            return func.ret
        arity = sum(self.size(t) for t, _n, _l in func.params)
        pushes = 0 if func.ret == VOID else self.size(func.ret)
        base = self.depth - arity
        if base + func.need > self.func.need:
            self.func.need = base + func.need
            self.func.need_line = e.line
        self.emit(func.forth, e.line, arity, pushes)
        if func.name not in self.func.callees:
            self.func.callees[func.name] = e.line
        return func.ret

    # ------------------------------------------------------- statements

    def statement(self, s):
        if isinstance(s, Block):
            self.scopes.append({})
            self.block_items(s.items)
            self.scopes.pop()
        elif isinstance(s, Empty):
            pass
        elif isinstance(s, ExprStmt):
            self.discard(s.expr, s.line)
        elif isinstance(s, If):
            self.condition(s.test)
            self.begin_if(s.line)
            self.statement(s.then)
            if s.otherwise is not None:
                self.begin_else(s.otherwise.line)
                self.statement(s.otherwise)
            self.end_if(s.line)
        elif isinstance(s, While):
            self.loop(s, s.test, s.body, None, test_first=True)
        elif isinstance(s, DoWhile):
            self.loop(s, s.test, s.body, None, test_first=False)
        elif isinstance(s, For):
            self.scopes.append({})
            if isinstance(s.init, list):
                for decl in s.init:
                    self.local(decl)
            elif s.init is not None:
                self.discard(s.init, s.line)
            self.loop(s, s.test, s.body, s.step, test_first=True)
            self.scopes.pop()
        elif isinstance(s, Switch):
            self.switch(s)
        elif isinstance(s, Break):
            self.jump(s, 'break')
        elif isinstance(s, Continue):
            self.jump(s, 'continue')
        elif isinstance(s, Return):
            self.return_(s)
        elif isinstance(s, Decl):
            self.local(s)
        else:
            raise AssertionError(s)

    def discard(self, e, line):
        """An expression evaluated for its effect: whatever it leaves on the
        stack is dropped."""
        before = self.depth
        self.value(e, used=False)
        self.drop(self.depth - before, line)

    def block_items(self, items, is_body=False):
        """The items of a block in order. After a statement a break or a
        continue may leave, the rest of the block is wrapped in a test that
        it did not."""
        opened = []
        for index, item in enumerate(items):
            if isinstance(item, Decl):
                self.local(item)
                continue
            if is_body and index == len(items) - 1 and \
                    isinstance(item, Return):
                self.return_(item, last=True)
                continue
            self.statement(item)
            kinds = _jumps(item)
            rest = items[index + 1:]
            if kinds and rest:
                targets = self.targets(kinds, item)
                self.guard(targets, item.line)
                self.begin_if(item.line)
                opened.append(item.line)
        for line in reversed(opened):
            self.end_if(line)

    def targets(self, kinds, tok):
        found = []
        for kind in sorted(kinds):
            target = self.target(kind, tok)
            if target not in found:
                found.append(target)
        return found

    def target(self, kind, tok):
        for construct in reversed(self.constructs):
            if kind == 'break' or construct.kind == 'loop':
                return construct
        raise _error(tok, f"{kind} outside a loop" + (
            " or a switch" if kind == 'break' else ""))

    def guard(self, targets, line):
        """Push a flag: true while none of the constructs has been left."""
        for index, construct in enumerate(targets):
            self.lit(construct.flag, line)
            self.word('@', line)
            if construct.kind == 'loop':
                self.word('0=', line)
            else:
                self.lit(1, line)
                self.word('=', line)
            if index:
                self.word('and', line)

    def jump(self, s, kind):
        construct = self.target(kind, s)
        assert construct.flag is not None, kind
        self.lit(1 if kind == 'continue' else 2, s.line)
        self.lit(construct.flag, s.line)
        self.word('!', s.line)

    def loop(self, s, test, body, step, test_first):
        """A while, a do-while or a for: the structured words, with a flag
        cell where a break or a continue inside has to leave early."""
        jumps = _jumps(body)
        construct = _Construct('loop', s.line)
        line = s.line
        constant = None if test is None else self.fold(test)
        if test is None:
            constant = 1
        if jumps:
            construct.flag = self.temp('loop')
            self.lit(0, line)
            self.lit(construct.flag, line)
            self.word('!', line)
        self.constructs.append(construct)
        if not jumps and constant:
            # `while (true)`: round for ever, until the cap or a halt
            self.begin_loop(line)
            self.statement(body)
            if step is not None:
                self.step(step, line)
            self.end_loop('again', line)
        elif test_first:
            self.begin_loop(line)
            self.loop_test(construct, test, constant, jumps, line)
            self.word('while', line)
            self.statement(body)
            if step is not None:
                if 'break' in jumps:
                    self.lit(construct.flag, line)
                    self.word('@', line)
                    self.lit(2, line)
                    self.word('<', line)
                    self.begin_if(line)
                    self.step(step, line)
                    self.end_if(line)
                else:
                    self.step(step, line)
            self.end_loop('repeat', line)
        else:
            self.begin_loop(line)
            self.statement(body)
            self.loop_test(construct, test, constant, jumps, line)
            self.word('while', line)
            self.end_loop('repeat', line)
        self.constructs.pop()

    def loop_test(self, construct, test, constant, jumps, line):
        """Push the loop's condition, false once a break has been asked
        for, with a continue's mark cleared on the way."""
        if not jumps:
            if constant is not None:
                self.lit('true' if constant else 'false', line)
            else:
                self.condition(test)
            return
        self.lit(construct.flag, line)
        self.word('@', line)
        if 'continue' in jumps:
            self.lit(2, line)
            self.word('<', line)
        else:
            self.word('0=', line)
        self.begin_if(line)
        if 'continue' in jumps:
            self.lit(0, line)
            self.lit(construct.flag, line)
            self.word('!', line)
        if constant is not None:
            self.lit('true' if constant else 'false', line)
        else:
            self.condition(test)
        self.begin_else(line)
        self.lit('false', line)
        self.end_if(line)

    def step(self, step, line):
        self.discard(step, line)

    def switch(self, s):
        t = self.type_of(s.value)
        if not is_number(t):
            raise _error(s.value, f"switch needs an int, not {spell(t)}")
        labels_seen = {}
        default_at = None
        for index, group in enumerate(s.groups):
            for label in group.labels:
                if label is None:
                    if default_at is not None:
                        raise ProgramError(group.line, "a switch has one "
                                                       "default")
                    default_at = index
                    continue
                value = self.fold(label, strict=True)
                if value is None:
                    raise _error(label, "a case label must be a constant "
                                        "number; a const int is not one in C")
                self.check_cell(value, label)
                if value in labels_seen:
                    raise _error(label, f"case {value} appears twice")
                labels_seen[value] = index
        construct = _Construct('switch', s.line)
        line = s.line
        cell = self.temp('switch')
        self.value_as(s.value, INT, "switch")
        self.lit(cell, line)
        self.word('!', line)
        if self.simple_switch(s):
            self.simple_groups(s, cell, construct)
            return
        # the general form: a cell says whether the switch has matched yet
        # (0), is running its statements (1) or has been left (2)
        construct.flag = self.temp('matched')
        self.lit(0, line)
        self.lit(construct.flag, line)
        self.word('!', line)
        self.constructs.append(construct)
        self.groups(s, cell, construct, default_at, labels_seen)
        self.constructs.pop()

    def simple_switch(self, s):
        """Whether every group but the last ends in a break, a return or
        a call that does not come back, so that no group falls into the
        next and the switch is an if-else chain."""
        for index, group in enumerate(s.groups):
            items = group.items
            trailing = items and isinstance(items[-1], Break)
            body = items[:-1] if trailing else items
            if 'break' in _group_jumps(body):
                return False
            if index < len(s.groups) - 1 and not trailing and \
                    not self.terminates(Block(body, group.line, group.line)):
                return False
        return True

    def simple_groups(self, s, cell, construct):
        """The if-else chain of a switch nobody falls through."""
        line = s.line
        ordered = [g for g in s.groups if None not in g.labels]
        default = next((g for g in s.groups if None in g.labels), None)
        for index, group in enumerate(ordered):
            labels = [label for label in group.labels if label is not None]
            for count, label in enumerate(labels):
                self.lit(cell, line)
                self.word('@', line)
                self.lit(self.fold(label, strict=True), line)
                self.word('=', line)
                if count:
                    self.word('or', line)
            self.begin_if(group.line)
            self.group_items(group, construct)
            if default is not None or index < len(ordered) - 1:
                self.begin_else(group.line)
        if default is not None:
            self.group_items(default, construct)
        for _ in range(len(ordered)):
            self.end_if(line)

    def group_items(self, group, construct):
        items = group.items
        if items and isinstance(items[-1], Break):
            items = items[:-1]
        self.scopes.append({})
        self.block_items(items)
        self.scopes.pop()

    def groups(self, s, cell, construct, default_at, labels_seen):
        """The groups of a switch with fall-through, each run while the
        switch is running; a continue inside guards the groups after it."""
        line = s.line
        opened = []
        for index, group in enumerate(s.groups):
            # has this group's label come up? only while nothing has yet
            first = group is s.groups[0]
            if not first:
                self.lit(construct.flag, line)
                self.word('@', line)
                self.word('0=', line)
                self.begin_if(group.line)
            unconditional = self.group_test(group, cell, s, default_at,
                                            labels_seen)
            if not unconditional:
                self.begin_if(group.line)
            self.lit(1, line)
            self.lit(construct.flag, line)
            self.word('!', line)
            if not unconditional:
                self.end_if(group.line)
            if not first:
                self.end_if(group.line)
            # run it while the switch is running
            self.lit(construct.flag, line)
            self.word('@', line)
            self.lit(1, line)
            self.word('=', line)
            self.begin_if(group.line)
            self.scopes.append({})
            self.block_items(group.items)
            self.scopes.pop()
            self.end_if(group.line)
            kinds = _group_jumps(group.items) - {'break'}
            rest = s.groups[index + 1:]
            if kinds and rest:
                targets = self.targets(kinds, group)
                self.guard(targets, group.line)
                self.begin_if(group.line)
                opened.append(group.line)
        for at in reversed(opened):
            self.end_if(at)

    def group_test(self, group, cell, s, default_at, labels_seen):
        """Push whether this group's labels name the switch's value; the
        default matches when no label of the whole switch does. Returns True
        instead, pushing nothing, when the group is bound to match: a
        default that is the last group, or one in a switch with no case."""
        line = group.line
        last = group is s.groups[-1]
        if None in group.labels and (last or not labels_seen):
            return True
        pushed = 0
        for label in group.labels:
            if label is None:
                for index, value in enumerate(labels_seen):
                    self.lit(cell, line)
                    self.word('@', line)
                    self.lit(value, line)
                    self.word('<>', line)
                    if index:
                        self.word('and', line)
            else:
                self.lit(cell, line)
                self.word('@', line)
                self.lit(self.fold(label, strict=True), line)
                self.word('=', line)
            if pushed:
                self.word('or', line)
            pushed += 1
        return False

    def return_(self, s, last=False):
        func = self.func
        if func.is_main:
            # main's value means nothing to the machine: only its effects
            # are kept, and the turn's thinking ends here
            if s.value is not None and not self.pure(s.value):
                self.discard(s.value, s.line)
            if not last:
                self.word('halt', s.line)
            return
        if func.ret == VOID:
            if s.value is not None:
                raise _error(s, f"{func.name} returns nothing; return "
                                f"without a value")
            if not last:
                self.word('exit', s.line)
            return
        if s.value is None:
            raise _error(s, f"{func.name} returns {spell(func.ret)}; return "
                            f"a value")
        have = self.value(s.value)
        if func.ret[0] in ('struct', 'ptr'):
            if have != func.ret:
                raise _error(s, f"{func.name} returns {spell(func.ret)}, not "
                                f"{spell(have)}")
        else:
            self.coerce(have, func.ret, s, f"{func.name}'s return")
        cells = self.size(func.ret)
        if not last:
            self.word('exit', s.line)
        # the value leaves with the return: the stack is as the function
        # found it
        self.depth -= cells

    # ----------------------------------------------------- declarations

    def local(self, decl):
        """A variable inside a function: a cell of the function's own; a
        const stands for its number; a static lives like a global."""
        tok = decl
        if decl.type[0] == 'struct':
            self.struct(decl.type[1], decl)
        if decl.type[0] == 'array':
            decl = self.sized(decl)
        if decl.const:
            if decl.type[0] not in ('int', 'bool'):
                raise _error(tok, "const names a number: a const int or a "
                                  "const bool")
            value = self.fold(decl.init) if decl.init is not None else None
            if value is None:
                raise _error(tok, f"const {decl.name} needs a constant "
                                  f"initialiser")
            self.declare(_Var(decl.name, decl.type, None, None, decl.line,
                              self.func, const=value), tok)
            return
        qualified = f"{self.func.name}.{decl.name}"
        if decl.static:
            var = self.declare_var(decl.name, decl.type, decl.line,
                                   qualified, self.func)
            self.declare(var, tok)
            if decl.init is not None:
                self.once(var, decl.init, decl.line, strict=True)
            return
        var = self.declare_var(decl.name, decl.type, decl.line, qualified,
                               self.func)
        self.declare(var, tok)
        if decl.init is not None:
            self.initialise(var, decl.init, decl.line)

    def sized(self, decl):
        """An array declaration with its size folded and checked."""
        size = self.fold(decl.type[2], strict=True)
        if size is None:
            raise _error(decl, f"the size of {decl.name}[] must be a constant "
                               f"number; a const int is not one in C")
        if size < 1:
            raise _error(decl, f"{decl.name}[{size}]: an array has at least "
                               f"one element")
        if size > MEMORY_CELLS:
            raise _error(decl, f"{decl.name}[{size}] is larger than the "
                               f"machine's {MEMORY_CELLS} cells")
        elem = decl.type[1]
        if elem[0] == 'struct':
            self.struct(elem[1], decl)
        return decl._replace(type=('array', elem, size))

    def initialise(self, var, init, line):
        """A local's initialiser, run each time the declaration is reached:
        a value, or a list for a struct or an array."""
        place = _Place('static', var.type, var=var)
        if var.type[0] == 'array':
            if not isinstance(init, InitList):
                raise _error(init, f"{var.name} is an array; initialise it "
                                   f"with {{...}}")
            elem = var.type[1]
            count = var.type[2]
            if len(init.items) > count:
                raise _error(init, f"too many initialisers for "
                                   f"{var.name}[{count}]")
            size = self.size(elem)
            for k in range(count):
                item = init.items[k] if k < len(init.items) else None
                if item is None:
                    for cell in range(size):
                        self.lit(0, line)
                        self.lit(var.forth, line)
                        self.offset(k * size + cell, line)
                        self.word('!', line)
                    continue
                self.init_value(item, elem, line)
                for cell in reversed(range(size)):
                    self.lit(var.forth, line)
                    self.offset(k * size + cell, line)
                    self.word('!', line)
            return
        self.init_value(init, var.type, line)
        self.write(place, line)

    def init_value(self, init, t, line):
        """Push an initialiser's value as type t: a struct's fields in
        order, missing ones 0, as C fills them."""
        if t[0] == 'struct':
            struct = self.struct(t[1], init)
            if not isinstance(init, InitList):
                have = self.value(init)
                if have != t:
                    raise _error(init, f"cannot initialise {spell(t)} with "
                                       f"{spell(have)}")
                return
            fields = list(struct.fields.items())
            if len(init.items) > len(fields):
                raise _error(init, f"too many initialisers for struct "
                                   f"{struct.name}")
            for index, (fname, (ftype, _off)) in enumerate(fields):
                if index < len(init.items):
                    self.init_value(init.items[index], ftype, line)
                else:
                    for _ in range(self.size(ftype)):
                        self.lit(0, line)
            return
        if isinstance(init, InitList):
            raise _error(init, "braces belong to a struct or array "
                               "initialiser")
        if t[0] == 'ptr':
            have = self.value(init)
            if have != t:
                raise _error(init, f"cannot initialise {spell(t)} with "
                                   f"{spell(have)}")
            return
        self.value_as(init, t, "the initialiser")

    def once(self, var, init, line, strict):
        """A global's or a static's initialiser: constants, stored the first
        time the program runs. A zero is the memory's own starting value and
        costs nothing."""
        values = self.constant_values(var.type, init, strict, var.name)
        leaves = (self.leaves(var.type) if var.type[0] == 'struct'
                  else [('', var.type)])
        if var.type[0] == 'array':
            for k, value in enumerate(values):
                if value:
                    self.initialisers.append((var.forth, k, value, line))
            return
        for (suffix, _leaf), value in zip(leaves, values):
            if value:
                forth = var.leaves[suffix] if var.type[0] == 'struct' \
                    else var.forth
                self.initialisers.append((forth, 0, value, line))

    def constant_values(self, t, init, strict, name):
        """The cells of a constant initialiser for type t, in order."""
        if t[0] == 'array':
            if not isinstance(init, InitList):
                raise _error(init, f"{name} is an array; initialise it with "
                                   f"{{...}}")
            if len(init.items) > t[2]:
                raise _error(init, f"too many initialisers for "
                                   f"{name}[{t[2]}]")
            out = []
            for k in range(t[2]):
                if k < len(init.items):
                    out.extend(self.constant_values(t[1], init.items[k],
                                                    strict, name))
                else:
                    out.extend([0] * self.size(t[1]))
            return out
        if t[0] == 'struct':
            struct = self.struct(t[1], init)
            if not isinstance(init, InitList):
                raise _error(init, f"initialise struct {struct.name} with "
                                   f"{{...}}")
            fields = list(struct.fields.items())
            if len(init.items) > len(fields):
                raise _error(init, f"too many initialisers for struct "
                                   f"{struct.name}")
            out = []
            for index, (_fname, (ftype, _off)) in enumerate(fields):
                if index < len(init.items):
                    out.extend(self.constant_values(ftype, init.items[index],
                                                    strict, name))
                else:
                    out.extend([0] * self.size(ftype))
            return out
        if isinstance(init, InitList):
            raise _error(init, "braces belong to a struct or array "
                               "initialiser")
        if t[0] == 'ptr':
            raise _error(init, f"{name} is a pointer; a global pointer "
                               f"cannot be initialised")
        value = self.fold(init, strict=strict)
        if value is None:
            raise _error(init, f"the initialiser of {name} must be a "
                               f"constant: a global is initialised before "
                               f"anything runs")
        self.check_cell(value, init)
        if t == BOOL:
            value = 1 if value else 0
        return [value]

    # ------------------------------------------------------- functions

    def terminates(self, s):
        """Whether control cannot run off the end of a statement: it
        returns, halts, or loops for ever."""
        if isinstance(s, Return):
            return True
        if isinstance(s, ExprStmt):
            if isinstance(s.expr, Call):
                func = self.functions.get(s.expr.name)
                return func is not None and func.noreturn
            return False
        if isinstance(s, Block):
            return any(self.terminates(item) for item in s.items
                       if not isinstance(item, Decl))
        if isinstance(s, If):
            return s.otherwise is not None and self.terminates(s.then) \
                and self.terminates(s.otherwise)
        if isinstance(s, (While, For)):
            constant = 1 if s.test is None else self.fold(s.test)
            return bool(constant) and 'break' not in _jumps(s.body)
        if isinstance(s, DoWhile):
            constant = self.fold(s.test)
            return self.terminates(s.body) or (
                bool(constant) and 'break' not in _jumps(s.body))
        if isinstance(s, Switch):
            has_default = any(None in g.labels for g in s.groups)
            return has_default and all(
                self.terminates(Block(g.items, g.line, g.line))
                and 'break' not in _group_jumps(g.items) for g in s.groups)
        return False

    def lower_function(self, func):
        """One function as one definition of the machine: its parameters
        stored from the stack, its body, its return."""
        decl = func.body
        self.func = func
        self.scopes = [{}]
        self.constructs = []
        self.words = []
        self.decls = []
        self.depth = 0
        self.branches = []
        self.loops = []
        func.need = 0
        func.need_line = func.line
        if not func.is_main:
            func.forth = self.machine_name(func.name)
        params = []
        for ptype, pname, pline in func.params:
            if ptype == STRING:
                raise ProgramError(pline, "const char * belongs to say alone;"
                                          " the language has no strings")
            if ptype[0] == 'struct':
                self.struct(ptype[1], decl)
            var = self.declare_var(pname, ptype, pline,
                                   f"{func.name}.{pname}", func)
            self.declare(var, decl)
            params.append(var)
        if not func.is_main:
            # the arguments come in on the stack, the last on top
            self.depth = sum(self.size(v.type) for v in params)
            func.need = self.depth
            self.words.append((f": {func.forth}", func.line))
            for var in reversed(params):
                self.write(_Place('static', var.type, var=var), func.line)
        body = decl.body
        self.scopes.append({})
        self.block_items(body.items, is_body=True)
        self.scopes.pop()
        if func.ret != VOID and not func.is_main and \
                not self.terminates(body):
            raise ProgramError(body.end, f"{func.name} returns "
                                         f"{spell(func.ret)} but may reach "
                                         f"its end without a return")
        if func.noreturn and not self.terminates(body):
            raise ProgramError(body.end, f"{func.name} is _Noreturn but may "
                                         f"reach its end")
        if func.need > DATA_DEPTH:
            raise ProgramError(func.need_line, "this expression is too deep "
                                               "for the machine; split it")
        if not func.is_main:
            self.emit(';', body.end, 0, 0)
            self.depth = 0
        else:
            self.once_block(func)
        assert self.depth == 0 and not self.branches and not self.loops, (
            func.name, self.depth)
        self.rows.append(('blank', '', None))
        self.rows.extend(self.decls)
        self.rows.extend(self.rows_of(self.words))
        self.func = None

    def once_block(self, main):
        """The initialisers of the globals and statics, run the first time
        the program runs and never again, ahead of main's body."""
        if not self.initialisers:
            return
        body = self.words
        self.words = []
        flag = self.machine_name('init.done')
        self.new_cells(flag, 1, main.line)
        line = main.line
        self.lit(flag, line)
        self.word('@', line)
        self.word('0=', line)
        self.begin_if(line)
        for forth, offset, value, at in self.initialisers:
            self.lit(value, at)
            self.lit(forth, at)
            self.offset(offset, at)
            self.word('!', at)
        self.lit('true', line)
        self.lit(flag, line)
        self.word('!', line)
        self.end_if(line)
        self.words.extend(body)

    # ------------------------------------------------------- the whole

    def register(self, items):
        """Structs, globals and functions, in source order."""
        definitions = []
        for item in items:
            if isinstance(item, StructDef):
                if item.name in self.structs:
                    raise ProgramError(item.line, f"struct {item.name} is "
                                                  f"already defined on line "
                                                  f"{self.structs[item.name].line}")
                fields = {}
                size = 0
                depth = 1
                for ftype, fname, fline in item.fields:
                    if fname in fields:
                        raise ProgramError(fline, f"struct {item.name} has two "
                                                  f"fields named {fname}")
                    if ftype[0] == 'struct':
                        if ftype[1] == item.name:
                            raise ProgramError(fline, f"struct {item.name} "
                                                      f"cannot hold itself")
                        held = self.struct(ftype[1], Num(0, fline, None))
                        depth = max(depth, held.depth + 1)
                        if depth > MAX_NEST:
                            raise ProgramError(
                                fline, f"struct {item.name} nests more than "
                                       f"{MAX_NEST} deep")
                    fields[fname] = (ftype, size)
                    size += self.size(ftype)
                    if size > MEMORY_CELLS:
                        raise ProgramError(
                            fline, f"struct {item.name} is larger than the "
                                   f"machine's {MEMORY_CELLS} cells")
                self.structs[item.name] = _Struct(item.name, fields, size,
                                                  item.line, depth)
            elif isinstance(item, Decl):
                self.global_(item)
            elif isinstance(item, FuncDef):
                if item.body is not None:
                    definitions.append(item)
                self.function_decl(item)
        return definitions

    def global_(self, decl):
        if decl.name in self.globals:
            raise _error(decl, f"{decl.name} is already declared on line "
                               f"{self.globals[decl.name].line}")
        if decl.name in self.functions:
            raise _error(decl, f"{decl.name} is already a function, declared "
                               f"on line {self.functions[decl.name].line}")
        if decl.type[0] == 'struct':
            self.struct(decl.type[1], decl)
        if decl.type[0] == 'array':
            decl = self.sized(decl)
        if decl.const:
            if decl.type[0] not in ('int', 'bool'):
                raise _error(decl, "const names a number: a const int or a "
                                   "const bool")
            value = (self.fold(decl.init, strict=True)
                     if decl.init is not None else None)
            if value is None:
                raise _error(decl, f"const {decl.name} needs a constant "
                                   f"initialiser")
            self.globals[decl.name] = _Var(decl.name, decl.type, None, None,
                                           decl.line, const=value)
            return
        var = self.declare_var(decl.name, decl.type, decl.line, decl.name)
        self.globals[decl.name] = var
        if decl.init is not None:
            self.once(var, decl.init, decl.line, strict=True)

    def function_decl(self, decl):
        held = self.functions.get(decl.name)
        if decl.name in self.globals:
            raise _error(decl, f"{decl.name} is already a variable, declared "
                               f"on line {self.globals[decl.name].line}")
        if decl.name in BUILTINS and decl.body is not None:
            raise _error(decl, f"{decl.name} is a function of unit.h and "
                               f"cannot be defined")
        if decl.name == 'main':
            if decl.ret != INT or decl.params:
                raise _error(decl, "main must be declared int main(void)")
            if decl.body is None:
                raise _error(decl, "main needs a body: it is run every turn")
        for ptype, pname, pline in decl.params:
            if ptype == STRING and decl.name != 'say':
                raise ProgramError(pline, "const char * belongs to say alone;"
                                          " the language has no strings")
            if ptype[0] == 'struct':
                self.struct(ptype[1], Num(0, pline, None))
            if ptype[0] == 'array':
                raise ProgramError(pline, "a parameter cannot be an array")
        if decl.ret[0] == 'array':
            raise _error(decl, "a function cannot return an array")
        if decl.ret[0] == 'struct':
            self.struct(decl.ret[1], decl)
        names = [pname for _t, pname, _l in decl.params]
        if len(set(names)) != len(names):
            raise _error(decl, f"{decl.name} names a parameter twice")
        if held is not None:
            if held.body is not None and decl.body is not None:
                raise _error(decl, f"{decl.name} is already defined on line "
                                   f"{held.line}")
            if held.ret != decl.ret or [t for t, _n, _l in held.params] != \
                    [t for t, _n, _l in decl.params]:
                raise _error(decl, f"{decl.name} is declared differently on "
                                   f"line {held.line}")
            if decl.body is not None:
                held.body = decl
                held.params = decl.params
                held.noreturn = held.noreturn or decl.noreturn
            return
        func = _Func(decl)
        if decl.body is not None:
            func.body = decl
        self.functions[decl.name] = func
        if func.is_main:
            self.main = func

    def call_graph(self, definitions):
        """Every function's direct callees, from its body; refuses a cycle
        naming it, and orders the definitions callees first."""
        order = []
        state = {}

        def calls_in(node, found):
            if isinstance(node, Call):
                func = self.functions.get(node.name)
                if func is not None and func.body is not None and \
                        node.name not in found:
                    found[node.name] = node.line
            if isinstance(node, tuple):
                for child in node:
                    if isinstance(child, (tuple, list)):
                        calls_in(child, found)
            elif isinstance(node, list):
                for child in node:
                    calls_in(child, found)

        callees = {}
        for decl in definitions:
            found = {}
            calls_in(decl.body, found)
            callees[decl.name] = found

        # a function's callees before it, walked without a call for each so
        # that a long chain of them is not deeper than Python will go
        for decl in definitions:
            if decl.name in state:
                continue
            path = [decl.name]
            left = [iter(callees[decl.name])]
            state[decl.name] = 'open'
            while path:
                callee = next(left[-1], None)
                if callee is None:
                    left.pop()
                    order.append(path.pop())
                    state[order[-1]] = 'done'
                elif state.get(callee) == 'open':
                    cycle = path[path.index(callee):] + [callee]
                    raise ProgramError(callees[path[-1]][callee],
                                       " calls ".join(cycle))
                elif callee not in state:
                    state[callee] = 'open'
                    path.append(callee)
                    left.append(iter(callees[callee]))
        return order

    def chains(self, order):
        """Refuse calls nested deeper than the return stack along any path
        from main. `order` has every function after those it calls."""
        longest = {}
        for name in order:
            best = []
            for callee in self.functions[name].callees:
                if len(longest[callee]) >= len(best):
                    best = [callee] + longest[callee]
            longest[name] = best
        below = longest['main']
        if len(below) > CALL_DEPTH:
            raise ProgramError(
                self.main.line, f"calls nest {len(below)} deep along "
                                f"{' -> '.join(['main'] + below)}; the "
                                f"machine allows {CALL_DEPTH}")

    def assemble(self):
        """The machine code and its line map, from the rows."""
        source_lines = self.source.splitlines()
        lines = []
        line_map = []
        last_comment = None

        def comment(line):
            nonlocal last_comment
            if line is not None and line != last_comment and \
                    1 <= line <= len(source_lines):
                lines.append(f"\\ {line}: {source_lines[line - 1].rstrip()}")
                line_map.append(line)
                last_comment = line

        for kind, text, line in self.rows:
            if kind == 'blank':
                if lines and lines[-1] != '':
                    lines.append('')
                    line_map.append(None)
                last_comment = None
            elif kind == 'note':
                lines.append(f"\\ {text}")
                line_map.append(None)
            else:
                comment(line)
                lines.append(text)
                line_map.append(line)
        return '\n'.join(lines) + ('\n' if lines else ''), line_map

    def rows_of(self, words):
        """Words as rows: one source line's words on one machine line, run
        over onto the next when it gets long."""
        rows = []
        current = []
        current_line = None
        for text, line in words:
            if line != current_line and current:
                rows.append(('words', ' '.join(current), current_line))
                current = []
            current_line = line
            if sum(len(w) + 1 for w in current) + len(text) > _WIDTH and current:
                rows.append(('words', ' '.join(current), current_line))
                current = []
            current.append(text)
        if current:
            rows.append(('words', ' '.join(current), current_line))
        return rows

    def compile(self):
        tokens = preprocess(self.source)
        items = _Parser(tokens).program()
        if not items:
            program = Program('')
            return Compiled(self.source, '', [], program, {}, {},
                            _listing(self.source, program, {}), 0)
        definitions = self.register(items)
        if self.main is None:
            raise ProgramError(1, "a program needs int main(void): it is what "
                                  "runs every turn")
        order = self.call_graph(definitions)
        for name in order:
            func = self.functions[name]
            if func.is_main:
                continue
            self.lower_function(func)
        self.lower_function(self.main)
        self.chains(order)
        if self.overflow_line is not None:
            raise ProgramError(self.overflow_line,
                               f"the program needs {self.address} cells of "
                               f"memory; the machine has {MEMORY_CELLS}")
        machine, line_map = self.assemble()
        return _compiled(
            self.source, machine, line_map, self.symbols,
            {name: (func.forth, func.line)
             for name, func in self.functions.items()
             if func.body is not None and not func.is_main}, self.address)


def compile(source):
    """A program's C compiled to the machine's Forth: a `Compiled`, or a
    `ProgramError` naming the line and what is wrong. By the Blood compiler
    where there is one, which answers alike; `blood.py` says which."""
    said = blood.answer(source)
    if said is None:
        return _Compiler(source).compile()
    return _compiled(source, said['machine'], said['line_map'],
                     said['symbols'], said['functions'], said['cells'])


def _compiled(source, machine, line_map, symbols, opened, cells):
    """The `Compiled` of a program's machine code. `opened` has each
    function's name in it and the line it is on."""
    program = Program(machine, line_map=line_map)
    functions = {name: (line, program.definitions[forth][1])
                 for name, (forth, line) in opened.items()}
    return Compiled(source, machine, line_map, program, dict(symbols),
                    functions, _listing(source, program, functions), cells)


def _listing(source, program, functions):
    """Each source line with its ticks and, where a function opens, the
    function's name and total."""
    by_line = {}
    for item in program.code:
        if item.line is not None:
            by_line[item.line] = by_line.get(item.line, 0) + item.cost
    opened = {}
    for name, (line, total) in functions.items():
        opened.setdefault(line, (name, total))
    return [(number, raw, by_line.get(number), opened.get(number))
            for number, raw in enumerate(source.splitlines(), 1)]


# ----------------------------------------------------------- the cost table

# the table a player reads wherever a program is written: each operation of
# the language and each function of unit.h with its ticks. Every row carries
# a line of C that uses it, and the table is built by compiling that line, so
# what it says a line costs is what the compiler charges

_TABLE_PROLOGUE = """#include <unit.h>
#define NEED 3
int x, y;
int seen[8];
int *q;
struct point p;
struct size board;
struct cell here;
struct enemy foe;
struct contact fight;
struct sighting seen_at;
struct message word;
_Noreturn void rest(void) { sleep(1); }
void step(int direction) { move(direction); }
"""

# (what, its own ticks, a line that uses it, what the line's cost is made of,
# where the line goes: main or a function). Its own ticks are the words the
# compiler emits for it, priced by the machine's tariff
def _operation_rows():
    t = TICKS
    number = NUMBER_TICKS
    read = number + t['@']
    write = number + t['!']
    return [
        ('a number, or a name from #define or const', number,
         'x = NEED;', 'the number and the store', 'main'),
        ('reading a variable', read,
         'x = y;', 'the address and the fetch, then the store', 'main'),
        ('assigning to a variable', write,
         'x = 5;', 'the number, then the address and the store', 'main'),
        ('+ -', t['+'],
         'x = y + 1;', 'a read, the number, the sum and the store', 'main'),
        ('* / %', t['*'],
         'x = y * 2;', 'a read, the number, the product and the store',
         'main'),
        ('& | ^', t['and'],
         'x = y & 1;', 'a read, the number, the and and the store', 'main'),
        ('<< by a constant', number + t['*'],
         'x = y << 1;', 'a multiplication by the power of two', 'main'),
        ('>> by a constant', 2 * number + t['dup'] + t['0<'] + t['if']
         + t['-'] + t['/'],
         'x = y >> 1;', 'a division by the power of two, with a test and a '
         'correction so that a negative number rounds as C does', 'main'),
        ('== != < > in a test', t['='],
         'if (x == y) hold();', 'two reads, the comparison, the test and the '
         'call', 'main'),
        ('<= >= in a test', t['>'] + t['0='],
         'if (x <= y) hold();', 'a comparison and a not', 'main'),
        ('a comparison kept as a value', t['='] + t['negate'],
         'x = y < 1;', 'the comparison, then one tick to make it a 0 or a 1',
         'main'),
        ('! in a test', t['0='],
         'if (!x) hold();', 'as a value, 1 more', 'main'),
        ('- or ~ before a value', t['negate'],
         'x = -y;', 'a read, the negation and the store', 'main'),
        ('&& || in a test', t['if'] + t['else'] + number,
         'if (x > 0 && y > 0) hold();', 'the branch; the right side is only '
         'paid when it is reached', 'main'),
        ('? :', t['if'] + t['else'],
         'x = y > 0 ? 1 : 2;', 'the test, the branch, one of the values and '
         'the store', 'main'),
        ('x++ x--', read + t['1+'] + write,
         'x++;', 'a read, the step and the store', 'main'),
        ('x += ... and the other compound assignments', read + t['+'] + write,
         'x += 2;', 'a read, the number, the sum and the store', 'main'),
        ('if', t['if'],
         'if (x) hold();', 'a read, the test and the call', 'main'),
        ('else', t['else'],
         'if (x) hold(); else rest();', 'the test and both calls; one branch '
         'runs, the test is paid once', 'main'),
        ('a loop: every lap', t['while'] + t['repeat'],
         'while (x > 0) x--;', 'the test, the lap and the step, paid every '
         'lap', 'main'),
        ('while (true): every lap', t['again'],
         'while (true) hold();', 'the hold and the jump back', 'main'),
        ('break or continue', 2 * number + t['!'],
         'while (x > 0) if (x-- == 3) break;', 'a mark in a cell the loop '
         'reads every lap, which makes each lap 6 dearer', 'main'),
        ('switch: each case tried', read + number + t['='] + t['if'],
         'switch (x) { case 1: hold(); break; default: rest(); }',
         'storing the value, then the case and the default', 'main'),
        ('calling a function', CALL_TICKS,
         'rest();', "and the function's total, shown on its opening line",
         'main'),
        ('taking an argument', write,
         'step(NORTH);', "the caller pays the direction and the call; the "
         "function's total pays 2 to take each argument into its cell",
         'main'),
        ('return from a function', t['exit'],
         'if (x < 0) return 1;', 'a read, the comparison, the test, the '
         'value and the return; the last statement returns for nothing',
         'function'),
        ('return in main', t['halt'],
         'if (x < 0) return 0;', "the turn's thinking ends: nothing to pay",
         'main'),
        ('indexing an array by a variable', read + t['+'],
         'x = seen[y];', 'the index and the addition on top of the read; an '
         'index that is a constant costs 1 or nothing', 'main'),
        ('copying a struct', 2 * write,
         'p = my_flag();', 'the sensor, then a store a field', 'main'),
        ('&x, the address of a variable', number,
         'q = &x;', 'an address is a number', 'main'),
        ('*q, what a pointer points at', t['@'],
         'x = *q;', 'a read of the pointer and one of its cell, then the '
         'store', 'main'),
    ]


# every function of unit.h: a line that calls it and what it answers
_BUILTIN_ROWS = [
    ('pos', 'p = pos();', 'where I stand'),
    ('health', 'x = health();', 'my health as the turn began'),
    ('energy', 'x = energy();', 'my energy as the turn began'),
    ('has_flag', 'if (has_flag()) hold();', 'whether I carry my flag'),
    ('me', 'x = me();', "my number among my type's units, from 0"),
    ('turn', 'x = turn();', 'the turn number'),
    ('extent', 'board = extent();', "the board's width and height"),
    ('dist', 'x = dist(3, 4);', 'how many steps from me to a square'),
    ('my_flag', 'p = my_flag();', 'where my flag stands, or -1 -1'),
    ('enemy_flag', 'p = enemy_flag();',
     'where the nearest enemy flag stands, or -1 -1'),
    ('contact', 'fight = contact();',
     'the enemy I fought last turn, or -1 in every field'),
    ('map', 'here = map(3, 4);',
     'what my army knows of a square, and from which turn'),
    ('enemy_at', 'foe = enemy_at(3, 4);',
     'the enemy my army remembers on a square, or -1 -1'),
    ('nearest_friend', 'seen_at = nearest_friend();',
     'the nearest square my army knows a friend on, with its distance'),
    ('nearest_enemy', 'seen_at = nearest_enemy();',
     'the nearest square my army knows an enemy on, with its distance'),
    ('nearest_unknown', 'seen_at = nearest_unknown();',
     'the nearest square my army knows nothing of, with its distance'),
    ('say', 'say("all", 1, 2, 3);',
     'three numbers to one of my units by name, or to "all"'),
    ('recv', 'word = recv();',
     'the oldest message in my inbox, ok false when there is none'),
    ('flush', 'flush();', 'empty my inbox'),
    ('move', 'move(NORTH);', 'my order for the turn: a step'),
    ('hold', 'hold();', 'my order for the turn: stay'),
    ('sleep', 'sleep(5);', 'sleep so many turns and end the thinking'),
    ('halt', 'halt();', "end the turn's thinking; the order stands"),
    ('abs', 'x = abs(y);', 'the absolute value'),
    ('sign', 'x = sign(y);', '-1, 0 or 1'),
    ('min', 'x = min(y, 3);', 'the lesser'),
    ('max', 'x = max(y, 3);', 'the greater'),
]

_PROTOTYPE = re.compile(r'^(?:_Noreturn )?[\w ]+?\**(\w+)\((.*)\);$', re.M)


def _prototypes():
    """Each builtin's prototype as unit.h declares it, by name."""
    found = {}
    for line in preprocessor.UNIT_H.splitlines():
        match = _PROTOTYPE.match(line.strip())
        if match:
            found[match.group(1)] = line.strip().rstrip(';')
    return found


def example_program(example, where='main'):
    """The program a cost table row's example line is priced in, and the
    line the example is: the table's prologue declares what the examples
    use, and the line goes in main, or in a function for a return."""
    if where == 'function':
        source = (_TABLE_PROLOGUE + 'int f(void) {\n' + example
                  + '\nreturn 0;\n}\nint main(void) {\nx = f();\n}\n')
    else:
        source = _TABLE_PROLOGUE + 'int main(void) {\n' + example + '\n}\n'
    return source, _TABLE_PROLOGUE.count('\n') + 2


def _priced(example, where):
    """What an example line costs: the program around it compiled, the
    line read off the listing."""
    source, at = example_program(example, where)
    compiled = compile(source)
    _number, raw, ticks, _opened = compiled.lines[at - 1]
    assert raw == example, (raw, example)
    return ticks or 0


_cost_table = None


def cost_table():
    """What a player reads beside the editor: each operation and each
    function of unit.h with its ticks, a line of C that uses it and what
    that line costs in all; the ticks a point of compute buys; and the
    machine's limits in the language's terms."""
    global _cost_table
    if _cost_table is None:
        prototypes = _prototypes()
        _cost_table = {
            'operations': [
                {'what': what, 'ticks': ticks, 'example': example,
                 'line_ticks': _priced(example, where), 'note': note}
                for what, ticks, example, note, where in _operation_rows()],
            'builtins': [
                {'name': name, 'prototype': prototypes[name],
                 'ticks': TICKS[BUILTINS[name]], 'example': example,
                 'line_ticks': _priced(example, 'main'), 'note': note}
                for name, example, note in _BUILTIN_ROWS],
            'ticks_per_compute': TICKS_PER_COMPUTE,
            'max_sleep': MAX_SLEEP,
            'cell_bits': CELL_BITS,
            'memory_cells': MEMORY_CELLS,
            'data_depth': DATA_DEPTH,
            'call_depth': CALL_DEPTH,
        }
    return _cost_table
