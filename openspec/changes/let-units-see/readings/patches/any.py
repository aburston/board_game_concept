"""Make a checkout of the game with sight into the game in which any type
may buy sight and gives nothing up for it: a type that sees, strikes and
thinks moves as it is ordered.
usage: any.py <checkout>"""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])

file = root / 'src/board_game_concept/domain/unit.py'
text = file.read_text(encoding='utf-8')
old = re.search(r'    def sentry\(self\):\n(?:        .*\n|\n)*?        return .*\n(?:            .*\n)*', text)
assert old, 'sentry of a unit'
body = old.group(0)
head = body[:body.index('        return ')]
text = text.replace(body, head + '        return False\n')
file.write_text(text, encoding='utf-8')

file = root / 'src/board_game_concept/domain/rule_program.py'
text = file.read_text(encoding='utf-8')
old = re.search(r'def sentry\(design\):\n(?:    .*\n|\n)*?    return .*\n(?:        .*\n)*', text)
assert old, 'sentry of a design'
body = old.group(0)
head = body[:body.index('    return ')]
text = text.replace(body, head + '    return False\n')
file.write_text(text, encoding='utf-8')
