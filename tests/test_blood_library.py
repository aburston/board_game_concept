"""The Blood library: that it builds from what the game says, and answers.

What needs the library is skipped where nobody has built it, with
`python blood/build.py`. The rest holds without it.
"""

import json
import re
import sys

import pytest

import blood_library
from blood_library import ROOT, build

sys.path.insert(0, str(ROOT / 'blood'))

import tables  # noqa: E402


@pytest.fixture(scope='module')
def library():
    where = blood_library.path()
    if where is None:
        pytest.skip('the Blood library is not built: python blood/build.py')
    return blood_library.Library(where)


def test_the_tables_say_what_the_python_says():
    assert tables.WRITTEN.read_text(encoding='utf-8') == tables.tables(), \
        'run python blood/tables.py'


def test_a_change_to_the_python_is_a_change_to_the_tables(monkeypatch):
    before = tables.tables()
    monkeypatch.setitem(tables.program.TICKS, 'leap', 3)
    assert tables.tables() != before
    monkeypatch.undo()
    monkeypatch.setitem(tables.preprocessor.HEADERS, 'unit.h', 'int x;')
    assert tables.tables() != before


def test_one_version_of_blood_is_named():
    package = (ROOT / 'blood' / 'workspace.blood').read_text(encoding='utf-8')
    assert re.search(r'toolchain: "(.+)"', package).group(1) == build.VERSION


def test_a_download_that_is_not_the_one_expected_is_refused(tmp_path):
    archive = tmp_path / 'blood.tar.gz'
    archive.write_bytes(b'something else')
    with pytest.raises(SystemExit, match='is not the file expected'):
        build.check(archive, build.SUMS['linux-x86_64'])


def test_it_answers(library):
    assert library.compile('int main(void) {}')


def test_an_answer_longer_than_the_room_for_it_is_asked_for_again(library):
    source = 'int main(void) {}'
    assert library.compile(source, room=3) == library.compile(source)
    json.dumps(library.compile(source))
