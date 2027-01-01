"""The Blood compiler gives the Python compiler's answer for every program.

The machine code, the line each of its lines came from, where every name
lives, and the line and words of a refusal, all alike: a price or a message
that differed would be a different game on a different machine.

The programs are every one in the repository, every one the compiler's own
tests compile, and ones made up from a seed. Comparing needs the library,
which `python blood/build.py` builds; that there are programs to compare does
not.
"""

import json
import os
import subprocess
import sys

import pytest

import blood_library
import program_maker
from blood_library import ROOT, expected

SEEDS = range(600)

# until the compiler is written. Strict, so that the day it passes this fails
# and has to go
UNWRITTEN = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='tasks 5 and 6 of compile-programs-in-blood')


@pytest.fixture(scope='module')
def library():
    where = blood_library.path()
    if where is None:
        pytest.skip('the Blood library is not built: python blood/build.py')
    return blood_library.Library(where)


def in_the_repository():
    """Every C program git keeps here."""
    names = subprocess.run(
        ['git', 'ls-files', '-z', '*.c'], cwd=ROOT, check=True,
        capture_output=True, text=True).stdout.split('\0')
    return [(ROOT / name).read_text(encoding='utf-8')
            for name in names if name]


@pytest.fixture(scope='module')
def in_the_tests(tmp_path_factory):
    """Every program the compiler's and the preprocessor's tests compile,
    written down by running them."""
    found = tmp_path_factory.mktemp('programs') / 'programs.json'
    here = ROOT / 'tests'
    subprocess.run(
        [sys.executable, '-m', 'pytest', '-q', '-p', 'program_recorder',
         '-p', 'no:cacheprovider', here / 'test_c_compiler.py',
         here / 'test_preprocessor.py'],
        cwd=ROOT, check=True, capture_output=True,
        env={**os.environ, 'PROGRAMS_TO': str(found),
             'PYTHONPATH': os.pathsep.join(
                 [str(ROOT / 'src'), str(here)])})
    return json.loads(found.read_text(encoding='utf-8'))


def compare(library, programs, record_property):
    """Hold the two to one answer for each program, naming the first that
    differs and how many did."""
    compared, differing = 0, []
    for source in programs:
        wanted = expected(source)
        if wanted is None:
            continue
        compared += 1
        if library.compile(source) != wanted:
            differing.append(source)
    record_property('programs compared', compared)
    print(f'{compared} programs compared')
    assert compared
    if differing:
        source = min(differing, key=len)
        raise AssertionError(
            f'{len(differing)} of {compared} differ. The shortest:\n{source}\n'
            f'Python: {expected(source)}\nBlood:  {library.compile(source)}')


# --- that there is something to compare


def test_the_repository_has_programs():
    assert len(in_the_repository()) > 20


def test_the_tests_have_programs_both_taken_and_refused(in_the_tests):
    answers = [expected(source) for source in in_the_tests]
    assert sum(answer is not None and 'machine' in answer
               for answer in answers) > 100
    assert sum(answer is not None and 'message' in answer
               for answer in answers) > 100


def test_a_seed_is_always_the_same_program():
    # in another process, with another hash seed, where a set would be read
    # in another order
    asked = ('import program_maker as m, json;'
             'print(json.dumps([[m.valid(s), m.broken(s)] '
             'for s in range(50)]))')
    told = [subprocess.run(
        [sys.executable, '-c', asked], check=True, capture_output=True,
        cwd=ROOT / 'tests', env={**os.environ, 'PYTHONHASHSEED': seed}).stdout
            for seed in ('1', '2')]
    assert told[0] == told[1]


def test_made_up_programs_are_of_both_kinds():
    taken = [expected(program_maker.valid(seed)) for seed in range(150)]
    assert sum('machine' in answer for answer in taken if answer) > 75
    spoiled = [expected(program_maker.broken(seed)) for seed in range(150)]
    refusals = {answer['message'] for answer in spoiled
                if answer and 'message' in answer}
    assert len(refusals) > 40


# --- the comparison


@UNWRITTEN
def test_programs_in_the_repository(library, record_property):
    compare(library, in_the_repository(), record_property)


@UNWRITTEN
def test_programs_in_the_tests(library, in_the_tests, record_property):
    compare(library, in_the_tests, record_property)


@UNWRITTEN
@pytest.mark.parametrize('made', [program_maker.valid, program_maker.broken])
def test_programs_made_up(library, made, record_property):
    compare(library, map(made, SEEDS), record_property)
