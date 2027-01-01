"""Which compiler a program is compiled by, and what becomes of a fault in it.

`BOARD_GAME_COMPILER` chooses. What needs the library is skipped where nobody
has built it, with `python blood/build.py`.
"""

import os
import shutil
import threading

import pytest

import blood_library
from board_game_concept.domain import blood, compiler
from board_game_concept.domain.program import ProgramError
from board_game_concept.http.app import create_app
from board_game_concept.service import games
from board_game_concept.service.commands import SetProgram

SOURCE = ('#include <unit.h>\nint seen;\nint step(int by) {\n'
          '    return by + 1;\n}\nint main(void) {\n    seen = step(2);\n'
          '    move(NORTH);\n}\n')
WRONG = 'int main(void) {\n    hold()\n}\n'


@pytest.fixture(autouse=True)
def _unset(monkeypatch):
    """Nothing chosen, and the library looked for anew."""
    monkeypatch.delenv(blood.COMPILER_ENV, raising=False)
    monkeypatch.delenv(blood.LIBRARY_ENV, raising=False)
    blood._load.cache_clear()
    yield
    blood._load.cache_clear()


@pytest.fixture(name='built')
def _built():
    where = blood_library.path()
    if where is None:
        pytest.skip('the Blood library is not built: python blood/build.py')
    return where


@pytest.fixture(name='checkout')
def _checkout(tmp_path, monkeypatch):
    """A checkout where nothing has been built."""
    (tmp_path / 'blood').mkdir()
    (tmp_path / 'blood' / 'library.blood').write_text('')
    monkeypatch.setattr(blood, '_CHECKOUT', tmp_path)
    return tmp_path


@pytest.fixture(name='failing')
def _failing(built, monkeypatch):
    """The library, failing at every program whose text has `fail` in it."""
    monkeypatch.setenv(blood.LIBRARY_ENV, str(built))
    held = blood._chosen()
    works = held.compile

    def compile_or_fail(text, *rest):
        return (held.fault if b'fail' in text else works)(text, *rest)
    monkeypatch.setattr(held, 'compile', compile_or_fail)
    return held


def _put_library(checkout, built):
    made = checkout / 'build' / 'blood' / built.parent.name / built.name
    made.parent.mkdir(parents=True)
    shutil.copy(built, made)
    return made


# --- which one


@pytest.mark.parametrize('asked', [None, ''])
def test_without_a_library_python_compiles(checkout, monkeypatch, asked):
    if asked is not None:
        monkeypatch.setenv(blood.COMPILER_ENV, asked)
    assert blood.using() == 'python'
    assert compiler.compile(SOURCE).ticks


def test_blood_asked_for_and_not_there_is_said(checkout, monkeypatch, tmp_path):
    monkeypatch.setenv(blood.COMPILER_ENV, 'blood')
    with pytest.raises(blood.CompilerFault, match='there is no library'):
        compiler.compile(SOURCE)
    with pytest.raises(blood.CompilerFault, match='blood/build.py'):
        create_app(base_path=str(tmp_path), backend='sqlite')


def test_a_file_that_is_not_the_library_is_not_used(tmp_path, monkeypatch):
    other = tmp_path / 'other.so'
    other.write_text('not one')
    monkeypatch.setenv(blood.LIBRARY_ENV, str(other))
    assert blood.using() == 'python'
    monkeypatch.setenv(blood.COMPILER_ENV, 'blood')
    with pytest.raises(blood.CompilerFault, match='cannot be used'):
        blood.using()


def test_a_compiler_there_is_not_is_refused(monkeypatch):
    monkeypatch.setenv(blood.COMPILER_ENV, 'rust')
    with pytest.raises(blood.CompilerFault, match='may be blood or python'):
        blood.using()


def test_with_a_library_blood_compiles(checkout, built):
    _put_library(checkout, built)
    assert blood.using() == 'blood'


def test_python_asked_for_compiles_though_there_is_a_library(
        checkout, built, monkeypatch):
    _put_library(checkout, built)
    monkeypatch.setenv(blood.COMPILER_ENV, 'python')
    assert blood.using() == 'python'
    assert blood.answer(SOURCE) is None


def test_a_library_older_than_its_source_is_not_used(
        checkout, built, monkeypatch):
    made = _put_library(checkout, built)
    changed = (checkout / 'blood' / 'library.blood').stat().st_mtime
    os.utime(made, (changed - 5, changed - 5))
    assert blood.using() == 'python'
    monkeypatch.setenv(blood.COMPILER_ENV, 'blood')
    with pytest.raises(blood.CompilerFault, match='older than its source'):
        blood.using()


# --- and that it does not matter


def _all_of(source, monkeypatch, name):
    monkeypatch.setenv(blood.COMPILER_ENV, name)
    try:
        made = vars(compiler.compile(source))
    except ProgramError as refusal:
        return refusal.line, refusal.message
    program = made.pop('program')
    return made, program.ticks, program.definitions, program.code


@pytest.mark.parametrize('source', [
    SOURCE, WRONG, '', 'int main(void) {}', '/* \ud800 */ int main(void) {}'])
def test_either_gives_the_whole_of_the_same_answer(
        built, monkeypatch, source):
    monkeypatch.setenv(blood.LIBRARY_ENV, str(built))
    assert _all_of(source, monkeypatch, 'blood') == \
        _all_of(source, monkeypatch, 'python')


def test_an_answer_with_no_room_is_asked_for_again(built, monkeypatch):
    monkeypatch.setenv(blood.LIBRARY_ENV, str(built))
    held = blood._chosen()
    whole = held.call(held.compile, SOURCE.encode())
    for room in (1, 7, len(whole) - 1, len(whole)):
        assert held.call(held.compile, SOURCE.encode(), room) == whole


def test_many_threads_compile_at_once(built, monkeypatch):
    monkeypatch.setenv(blood.LIBRARY_ENV, str(built))
    held = blood._chosen()
    wrong = []

    def work(number):
        for times in range(200):
            source = f'int x;\nint main(void) {{ x = {number * 1000 + times}; }}'
            if f'{number * 1000 + times} x !' not in \
                    compiler.compile(source).machine:
                wrong.append(number)
            try:
                held.call(held.fault, b'x')
                wrong.append('no fault')
            except blood.CompilerFault:
                pass
    threads = [threading.Thread(target=work, args=(n,)) for n in range(8)]
    for each in threads:
        each.start()
    for each in threads:
        each.join()
    assert not wrong


# --- a fault in it


def test_a_fault_is_not_a_refusal_and_the_next_program_compiles(failing):
    with pytest.raises(blood.CompilerFault, match='assertion_failed') as caught:
        compiler.compile('fail')
    assert not isinstance(caught.value, ProgramError)
    assert compiler.compile(SOURCE).ticks


def test_a_server_answers_a_fault_as_its_own_and_goes_on(failing, tmp_path):
    client = create_app(base_path=str(tmp_path), backend='sqlite').test_client()
    answer = client.post('/_/program/check', json={'program': 'fail'})
    assert answer.status_code == 500
    assert 'fault of the server' in answer.get_json()['error']
    assert 'assertion' not in answer.get_data(as_text=True)
    good = client.post('/_/program/check', json={'program': SOURCE})
    assert good.status_code == 200 and good.get_json()['ok'] is True


def test_setting_a_program_does_not_call_a_fault_a_mistake(failing):
    class Session:
        player_number = 1

        def getNewGame(self):
            return True

        def getPlayers(self):
            return {1: {'types': {'Runner': {
                'name': 'Runner', 'symbol': 'r', 'attack': 1, 'health': 4,
                'energy': 10, 'compute': 3}}}}

    with pytest.raises(blood.CompilerFault):
        games.set_program(Session(), SetProgram(type_name='Runner',
                                                program='fail'))
