"""The one dark scheme, held to the contrast the interface promises."""

import os
import re

import pytest

STATIC = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'src', 'board_game_concept', 'http', 'static')

with open(os.path.join(STATIC, 'style.css'), encoding='utf-8') as _file:
    SHEET = _file.read()
TOKENS = dict(re.findall(r'(--[\w-]+):\s*(#[0-9a-f]{6});', SHEET))

PLAYERS = ('--mine', '--theirs', '--third', '--fourth')
STATISTICS = ('--attack', '--health', '--energy', '--compute')
SOFT = ('--mine-soft', '--theirs-soft', '--accent-soft', '--warn-soft',
        '--danger-soft')


def _light(colour):
    """The relative luminance WCAG 2 defines."""
    parts = [int(colour[at:at + 2], 16) / 255 for at in (1, 3, 5)]
    red, green, blue = (
        part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4
        for part in parts)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _contrast(one, other):
    first, second = sorted((_light(TOKENS[one]), _light(TOKENS[other])))
    return (second + 0.05) / (first + 0.05)


def test_the_measure_is_right():
    TOKENS.update({'black': '#000000', 'white': '#ffffff'})
    assert _contrast('black', 'white') == pytest.approx(21)


def test_there_is_one_scheme_and_it_is_dark():
    assert 'prefers-color-scheme' not in SHEET
    assert re.findall(r'color-scheme:\s*([^;]+);', SHEET) == ['dark']
    assert _light(TOKENS['--page']) < 0.01


@pytest.mark.parametrize('behind', ('--page', '--card'))
@pytest.mark.parametrize('text', (
    '--ink', '--ink-soft', '--accent', '--warn', '--danger',
    *PLAYERS, *STATISTICS))
def test_text_can_be_read(text, behind):
    assert _contrast(text, behind) >= 4.5


@pytest.mark.parametrize('behind', SOFT)
@pytest.mark.parametrize('text', ('--ink', '--ink-soft'))
def test_text_can_be_read_on_a_tint(text, behind):
    assert _contrast(text, behind) >= 4.5


@pytest.mark.parametrize('tint', SOFT)
def test_a_colour_can_be_read_on_its_own_tint(tint):
    assert _contrast(tint.removesuffix('-soft'), tint) >= 4.5


def test_the_words_on_a_main_button_can_be_read():
    assert _contrast('--page', '--accent') >= 4.5


@pytest.mark.parametrize('behind', ('--page', '--card', *SOFT))
@pytest.mark.parametrize('drawn', (*PLAYERS, *STATISTICS, '--edge'))
def test_what_is_drawn_can_be_seen(drawn, behind):
    assert _contrast(drawn, behind) >= 3


def test_every_colour_a_rule_names_is_defined():
    used = set(re.findall(r'var\((--[\w-]+)', SHEET))
    # set on the element that uses them rather than in the theme
    assert used - set(re.findall(r'(--[\w-]+):', SHEET)) <= {'--letters',
                                                               '--tail'}


def test_a_players_colour_means_ownership_and_nothing_else():
    """Nothing pressed, chosen or gone wrong is coloured as a player."""
    for selector in (r'button\.primary', r'button\.danger', r'\.lost',
                     r'\.board \.selected', r'\.replay-controls \.scrubber',
                     r'ul\.feed li\.fought'):
        rules = re.findall(selector + r'\s*\{([^}]*)\}', SHEET)
        assert rules, selector
        for token in PLAYERS:
            assert f'var({token}' not in ''.join(rules), selector
