"""The programming guide's examples are programs the compiler accepts.

Every fenced block marked `c` in `PROGRAMMING_GUIDE.md` is run through the
game's compiler, and through the system's C compiler when there is one, so
that an example a reader copies is one that would be accepted and the guide
cannot drift from the language it describes. The copy of `unit.h` is the
header the game ships; the cost tables are the compiler's own, row for row;
the machine code shown is what the compiler emits for the program above it;
and the default hunter the guide reads through is the one the catalogue
ships.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from board_game_concept.domain import preprocessor
from board_game_concept.domain.compiler import compile, cost_table

GUIDE = Path(__file__).resolve().parent.parent / 'PROGRAMMING_GUIDE.md'
CC = shutil.which('cc')


def c_blocks():
    return re.findall(r'```c\n(.*?)```', GUIDE.read_text(), re.S)


def is_the_header(block):
    return '#ifndef UNIT_H' in block


def programs():
    return [block for block in c_blocks() if not is_the_header(block)]


def section(heading):
    """The text of one `## ` section of the guide, by its heading."""
    text = GUIDE.read_text()
    return text.split(f'\n## {heading}', 1)[1].split('\n## ', 1)[0]


def test_the_guide_has_c_examples():
    assert len(programs()) >= 15


def test_the_guide_has_no_examples_in_the_old_languages():
    text = GUIDE.read_text()
    assert '```asm' not in text
    # the machine's own words appear once, as the machine code of the
    # program above them, in the section that is about asking for them
    machine = section('12. The machine code')
    assert text.count('```forth') == 1
    assert '```forth' in machine


def test_the_header_shown_is_the_one_the_game_ships():
    headers = [block for block in c_blocks() if is_the_header(block)]
    assert len(headers) == 1
    assert headers[0].strip() == preprocessor.UNIT_H.strip()


@pytest.mark.parametrize('block', programs(),
                         ids=lambda block: block.strip().splitlines()[2][:50])
def test_every_example_in_the_guide_is_accepted(block):
    compiled = compile(block)
    # every example is a whole program with something to run, not a fragment
    assert compiled.program.code, 'an example with nothing to run'


@pytest.mark.skipif(CC is None, reason='no C compiler installed')
@pytest.mark.parametrize('block', programs(),
                         ids=lambda block: block.strip().splitlines()[2][:50])
def test_a_c_compiler_accepts_every_example(block, tmp_path):
    include = tmp_path / 'include'
    include.mkdir(exist_ok=True)
    (include / 'unit.h').write_text(preprocessor.UNIT_H, encoding='utf-8')
    path = tmp_path / 'example.c'
    path.write_text(block, encoding='utf-8')
    done = subprocess.run(
        [CC, '-std=c11', '-fsyntax-only', '-Wall', '-Wextra', '-Werror',
         '-I', str(include), str(path)],
        capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def _rows(text, first):
    """The rows of a cost table: (first cell, ticks, example, line ticks)."""
    pattern = re.compile(r'^\| ' + first + r' \| (\d+) \| `(.+?)` \| (\d+) \| .* \|$',
                         re.M)
    return [(what.replace('\\|', '|'), int(ticks), example, int(line))
            for what, ticks, example, line in pattern.findall(text)]


def test_the_cost_tables_are_the_compilers():
    """Every operation and every builtin, at the compiler's own prices and
    with its own examples, in its order, and nothing else."""
    costs = section('8. What everything costs')
    table = cost_table()
    operations = _rows(costs.split('### Operations', 1)[1]
                       .split('### Functions', 1)[0], r'(.+?)')
    assert operations == [(row['what'], row['ticks'], row['example'],
                           row['line_ticks']) for row in table['operations']]
    builtins = _rows(costs.split('### Functions', 1)[1]
                     .split('### The machine', 1)[0], r'`(.+?)`')
    assert builtins == [(row['prototype'], row['ticks'], row['example'],
                         row['line_ticks']) for row in table['builtins']]


def test_the_limits_stated_are_the_machines():
    limits = section('8. What everything costs').split('### The machine', 1)[1]
    table = cost_table()
    assert f"**{table['ticks_per_compute']} ticks**" in limits
    assert f"**{table['cell_bits']} bits**" in limits
    assert f"**{table['memory_cells']} cells**" in limits
    assert f"**{table['data_depth']} cells**" in limits
    assert f"**{table['call_depth']} deep**" in limits
    assert f"**{table['max_sleep']} turns**" in limits


def test_the_machine_code_shown_is_what_the_compiler_emits():
    """The one block of machine code is the sentry's, as compiled."""
    sentry = next(block for block in programs() if '/* sentry:' in block)
    shown = re.findall(r'```forth\n(.*?)```', GUIDE.read_text(), re.S)
    assert len(shown) == 1
    assert shown[0].strip() == compile(sentry).machine.strip()


def test_the_listing_shown_is_the_sentrys():
    """The `show program` listing in the guide prices the sentry as the
    client would."""
    import io
    from contextlib import redirect_stdout
    from board_game_concept.cli.render import print_program
    from board_game_concept.service.replay import program_view
    sentry = next(block for block in programs() if '/* sentry:' in block)
    out = io.StringIO()
    with redirect_stdout(out):
        print_program(program_view({'name': 'Sentry', 'compute': 2,
                                    'program': sentry}))
    assert out.getvalue().strip() in GUIDE.read_text()


def test_the_guide_reads_the_default_hunter_as_shipped():
    from board_game_concept.domain.army import hunter
    assert hunter(3) in GUIDE.read_text()
