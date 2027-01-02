"""A campaign's document, kept on either backend, and the mark a fight's
game carries.

The store is two words and a hold, so one test body is run against both
implementations: what was written is read back, a new store on the same
path finds it, and two accounts are kept apart.
"""

import os
import threading

import pytest

from board_game_concept.cli.session import make_repository
from board_game_concept.domain import Player
from board_game_concept.service import games
from board_game_concept.service.commands import AddPlayer
from board_game_concept.service.game import Game
from board_game_concept.storage.campaign_store import (
    CampaignStore, SqliteCampaignStore, YamlCampaignStore,
    make_campaign_store)

BACKENDS = ('yaml', 'sqlite')

DOCUMENT = {
    'version': 1, 'won': [1, 2], 'fights': 3,
    'types': [{'name': 'Runner', 'symbol': 'r', 'attack': 2, 'health': 4,
               'energy': 10, 'compute': 1,
               'rules': [{'when': {'id': 'always'},
                          'do': {'id': 'sleep', 'value': 3}}]}],
    'formations': {'1': {'units': [{'type': 'Runner', 'name': 'runner1',
                                    'x': 7, 'y': 15}], 'flag': 'runner1'}},
    'steps': {'1': {'fought': 2, 'won': 1,
                    'best': {'points': 17, 'turns': 10, 'ticks': 579}}},
}


@pytest.fixture(params=BACKENDS)
def backend(request):
    return request.param


def test_the_factory_gives_the_store_of_the_backend_asked_for(tmp_path):
    assert isinstance(make_campaign_store('yaml', str(tmp_path)),
                      YamlCampaignStore)
    assert isinstance(make_campaign_store('sqlite', str(tmp_path)),
                      SqliteCampaignStore)
    with pytest.raises(ValueError):
        make_campaign_store('papyrus', str(tmp_path))


def test_an_account_with_no_campaign_reads_none(backend, tmp_path):
    assert make_campaign_store(backend, str(tmp_path)).read(4) is None


def test_what_is_written_is_read_back(backend, tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    store.write(4, DOCUMENT)
    assert store.read(4) == DOCUMENT


def test_a_campaign_survives_a_new_store_on_the_same_path(backend, tmp_path):
    make_campaign_store(backend, str(tmp_path)).write(4, DOCUMENT)
    assert make_campaign_store(backend, str(tmp_path)).read(4) == DOCUMENT


def test_two_accounts_are_kept_apart(backend, tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    store.write(4, DOCUMENT)
    other = dict(DOCUMENT, won=[], fights=0)
    store.write(5, other)
    assert store.read(4) == DOCUMENT
    assert store.read(5) == other
    assert store.read(6) is None


def test_a_write_replaces_the_whole_document(backend, tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    store.write(4, DOCUMENT)
    store.write(4, {'version': 1, 'won': []})
    assert store.read(4) == {'version': 1, 'won': []}


def test_a_campaign_is_kept_under_campaigns_beside_the_games(backend,
                                                            tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    store.write(4, DOCUMENT)
    name = 'campaign.yaml' if backend == 'yaml' else 'campaign.sqlite3'
    assert os.path.isfile(tmp_path / 'campaigns' / '4' / name)
    assert store.root(4) == str(tmp_path / 'campaigns' / '4')


def test_a_write_that_fails_leaves_the_campaign_as_it_was(backend, tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    store.write(4, DOCUMENT)
    with pytest.raises(Exception):
        # a document that cannot be written down: neither backend can keep
        # an object, and neither may leave half of the rest behind
        store.write(4, {'version': 1, 'won': [object()]})
    assert store.read(4) == DOCUMENT
    assert not [name for name in os.listdir(store.root(4))
                if 'writing' in name]


def test_an_account_that_is_not_a_name_is_not_a_path(backend, tmp_path):
    store = make_campaign_store(backend, str(tmp_path))
    for account in ('../4', 'a/b', '', '..'):
        with pytest.raises(ValueError):
            store.root(account)


def test_one_accounts_campaign_is_held_by_one_caller_at_a_time(backend,
                                                               tmp_path):
    """Two callers each read a count and write one more, many times. Held,
    no increment is lost; another account's campaign is not held by it."""
    base = str(tmp_path)
    make_campaign_store(backend, base).write(4, {'count': 0})
    make_campaign_store(backend, base).write(5, {'count': 0})

    def add(times):
        store = make_campaign_store(backend, base)
        for _ in range(times):
            with store.held(4):
                document = store.read(4)
                document['count'] += 1
                store.write(4, document)

    threads = [threading.Thread(target=add, args=(25,)) for _ in range(4)]
    with make_campaign_store(backend, base).held(5):
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    assert make_campaign_store(backend, base).read(4) == {'count': 100}


def test_the_base_class_says_what_a_store_must_do(tmp_path):
    store = CampaignStore(str(tmp_path))
    with pytest.raises(NotImplementedError):
        store.read(4)
    with pytest.raises(NotImplementedError):
        store.write(4, {})


# ------------------------------------------- the mark a fight's game carries

def _registered(backend, base, gameno, campaign,
                budget=Player.DEFAULT_BUDGET):
    repository = make_repository(gameno, backend=backend, base_path=base)
    repository.ensure()
    repository.write_board(8, 8)
    if campaign:
        repository.mark_campaign()
    server = Game(repository, 0)
    server.load()
    for number in (1, 2):
        games.add_player(server, AddPlayer(number=number, budget=budget))
    assert server.serverSave()
    seat = Game(make_repository(gameno, backend=backend, base_path=base), 2)
    seat.load()
    return seat


def test_a_game_is_not_a_campaign_fight_until_it_is_marked(backend, tmp_path):
    repository = make_repository('plain', backend=backend,
                                 base_path=str(tmp_path))
    assert repository.is_campaign() is False
    repository.ensure()
    repository.write_board(8, 8)
    assert repository.is_campaign() is False
    repository.mark_campaign()
    repository.mark_campaign()
    assert make_repository('plain', backend=backend,
                           base_path=str(tmp_path)).is_campaign() is True


def test_a_campaign_fights_seat_holds_no_type_and_no_unit(backend, tmp_path):
    """With a budget that would pay for the whole default array, so that
    what keeps it off the board is the mark and nothing else."""
    seat = _registered(backend, str(tmp_path), 'fight', campaign=True)
    assert seat.campaign is True
    assert seat.getPlayers()[2]['types'] == {}
    assert list(seat.getBoard().units) == []
    assert seat.getDraft() == []


def test_an_unmarked_games_seat_holds_the_eight_and_the_array(backend,
                                                              tmp_path):
    seat = _registered(backend, str(tmp_path), 'plain', campaign=False)
    assert seat.campaign is False
    assert len(seat.getPlayers()[2]['types']) == 8
    assert len([unit for unit in seat.getBoard().units
                if unit.player.number == 2]) == 22
