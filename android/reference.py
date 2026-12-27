"""The desktop's half of `drive.cjs`: what the app is held to.

Serves the game as the app does, in a directory of its own, and prints one
line of JSON: where it is, the token that proves its player, the key it
answers to, and an army and formation known to win for every level of the
campaign, in order. The drive sends the same requests here and to the phone
and compares the answers. Runs until its standard input is closed.
"""

import json
import sys
import tempfile

from board_game_concept.http import embedded
from board_game_concept.service import campaign


def main():
    """Serve, say so, and wait."""
    url, token, key = embedded.start(tempfile.mkdtemp(), port=0)
    levels = [
        {'key': level.key, 'given': level.given is not None,
         **campaign.reference_setup(level)}
        for level in campaign.basics() + campaign.ladder()]
    print(json.dumps({'url': url, 'token': token, 'key': key,
                      'levels': levels}),
          flush=True)
    sys.stdin.read()


if __name__ == '__main__':
    main()
