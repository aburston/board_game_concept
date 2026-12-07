"""The programming guide's examples are programs the machine accepts.

Every fenced block marked `forth` in `PROGRAMMING_GUIDE.md` is run through
the compiler, so that an example a reader copies is one that would be
accepted, and the guide cannot drift from the language it describes. The
quick-reference card is held to the tariff word for word, and the default
hunter the guide reads through is the one the catalogue ships.
"""

import re
from pathlib import Path

import pytest

from board_game_concept.domain.program import Program, TICKS

GUIDE = Path(__file__).resolve().parent.parent / 'PROGRAMMING_GUIDE.md'


def forth_blocks():
    text = GUIDE.read_text()
    return re.findall(r'```forth\n(.*?)```', text, re.S)


def test_the_guide_has_forth_examples():
    assert len(forth_blocks()) >= 10


def test_the_guide_has_no_examples_in_the_old_language():
    text = GUIDE.read_text()
    assert '```asm' not in text
    for gone in ('#include', 'unit.h', 'JIF', 'SELF', 'preprocessor'):
        assert gone not in text, gone


@pytest.mark.parametrize('block', forth_blocks(),
                         ids=lambda block: block.strip().splitlines()[0][:40])
def test_every_forth_example_in_the_guide_is_accepted(block):
    program = Program(block)
    # every example is a whole program with words to run, not a fragment
    assert program.code, 'an example with nothing to run'


def test_the_quick_reference_card_is_the_tariff():
    """Every word of the machine, at the ticks the machine charges, and
    nothing the machine does not have."""
    text = GUIDE.read_text()
    card = text.split('## 8. Quick reference card', 1)[1].split('\n## ', 1)[0]
    rows = re.findall(r'^\| `([^`]+)` \| (\d+) \| `[^`]*` \|$', card, re.M)
    priced = {word: int(ticks) for word, ticks in rows}
    assert priced == TICKS


def test_the_guide_reads_the_default_hunter_as_shipped():
    from board_game_concept.domain.army import hunter
    assert hunter(3) in GUIDE.read_text()
