"""Where a game's state lives.

A repository reads and writes; it holds no rules. It does not know when a turn
may be resolved, who is allowed to move what, or that an order file appearing
means a player has committed - only how to put a thing somewhere and get it
back.

That line is the point of the interface. Everything above it is written against
these operations rather than against a directory of YAML, so the same game can
be kept somewhere else - a database, most likely - by writing another
implementation and changing nothing else.

The names are deliberately about game concepts rather than files:
`read_units`, not `read_units_yaml`. An implementation that keeps units in a
table should not have to pretend they are a document.
"""


class GameRepository:
    """The operations a game's storage has to offer.

    Subclasses implement all of them. This class exists to say what the set is,
    and to fail loudly rather than silently when one is missing.
    """

    # --- holding a game while it is used

    def held(self, read=False):
        """Hold this game while the caller reads or writes it.

        Used as a context manager. A caller holding a game for writing excludes
        every other holder; callers holding it for reading may hold it
        together. Which is what a turn being resolved needs and what a game
        being read needs, and the difference is the only thing a caller says.

        Holding is the repository's to arrange rather than the caller's, so
        that a repository keeping a game some other way can hold it some other
        way - a database implementing the same two words as a transaction.

        A game is never held across a wait for something a person must do. A
        commit barrier holds a turn open for as long as a player takes to
        decide, and a game held across that would be stopped rather than
        protected.
        """
        raise NotImplementedError

    # --- the game itself

    def ensure(self):
        """Make whatever the game needs to exist, exist."""
        raise NotImplementedError

    def read_board(self):
        """The board's dimensions as (size_x, size_y), or None if unset."""
        raise NotImplementedError

    def write_board(self, size_x, size_y):
        raise NotImplementedError

    def is_campaign(self):
        """Whether this game is a fight of somebody's campaign.

        A campaign fight is a game like any other in everything but what its
        seats start with: they are given no catalogue and no default array,
        and hold what the campaign gives them. The mark is set when the
        fight is made and never taken off.
        """
        raise NotImplementedError

    def mark_campaign(self):
        raise NotImplementedError

    def hides_flags(self):
        """Whether an enemy flag has to be found in this game.

        Fixed when the game is made. A game with nothing said was made when
        every flag was shown to everybody, and goes on showing them.
        """
        raise NotImplementedError

    def hide_flags(self):
        raise NotImplementedError

    def read_progress(self):
        """How far the game has got: the turn number, who is out, how it ended.

        Returns a record or None when no turn has been resolved yet.
        """
        raise NotImplementedError

    def write_progress(self, progress):
        raise NotImplementedError

    def read_units(self):
        """Every unit on the board, as plain records."""
        raise NotImplementedError

    def write_units(self, document):
        """The authoritative units record, as a plain-data document.

        A document is `{board, turn, player, units}`, the shape the files
        already held. Each backend serialises it its own way; the YAML one
        writes the same bytes it wrote before, and a database one inserts
        rows.
        """
        raise NotImplementedError

    # --- players

    def player_numbers(self):
        """The players this game holds."""
        raise NotImplementedError

    def read_player(self, number):
        """One player's record, or None if there is no such player.

        A record holds the player's number, their point budget, and their unit
        types. A stored record without a budget is malformed game data and is
        refused rather than defaulted: a budget is a rule the game was set up
        under, and carrying on without one would play the game by rules it was
        not set up with.
        """
        raise NotImplementedError

    def write_player(self, number, types, budget):
        """One player's types and the budget they were registered with.

        The budget is written every time, so that a record this repository
        produced always carries one and `read_player` never has to guess.
        """
        raise NotImplementedError

    # --- what a player can see

    def read_view(self, number):
        """The units last published to this player, as plain records."""
        raise NotImplementedError

    def write_view(self, number, document):
        """What this player has learned, as a plain-data document."""
        raise NotImplementedError

    # --- orders, and the commit barrier they signal

    def has_orders(self, number):
        """Whether this player has orders the turn has not yet consumed."""
        raise NotImplementedError

    def read_orders(self, number):
        raise NotImplementedError

    def write_orders(self, number, document):
        """The orders this player is publishing, as a plain-data document."""
        raise NotImplementedError

    def clear_orders(self):
        """Discard every player's orders, the turn having consumed them."""
        raise NotImplementedError

    def committed_players(self, turn=None):
        """The players who have committed, for this turn if one is named.

        Naming a turn is the question the commit barrier actually asks. Asking
        without one is asking who has ever committed.
        """
        raise NotImplementedError

    def mark_committed(self, number, turn=None):
        """Record that this player has committed, and for which turn."""
        raise NotImplementedError

    def has_committed(self, number):
        raise NotImplementedError

    def clear_commits(self):
        """Consume every player's commit, the turn having been resolved.

        A commit belongs to the turn it was made for, the way orders do, and
        is spent when that turn is resolved. Having ever committed is a
        different fact and survives this.
        """
        raise NotImplementedError

    # --- work a session has not committed yet

    def read_draft(self, number):
        """This session's uncommitted work, or None if it has none.

        Read only for the session it belongs to. A repository will hand over
        any draft it is asked for, because a repository holds no rules; not
        asking for another player's is the caller's part of the bargain, the
        same way a client reads its own view rather than the whole board.
        """
        raise NotImplementedError

    def write_draft(self, number, draft):
        raise NotImplementedError

    def clear_draft(self, number):
        """Discard this session's draft, committed or abandoned."""
        raise NotImplementedError

    # --- refused orders

    def read_rejections(self, number):
        raise NotImplementedError

    def write_rejections(self, number, rejected, turn=None):
        raise NotImplementedError

    # --- what the turns did
    #
    # Two records of the same resolution. `turn_events` is the whole of it,
    # which is what a session entitled to the whole game reads; a seat's feed
    # is the part of it that seat was entitled to be told, decided when the
    # turn was resolved and by what that seat could see at the time. The
    # filtering cannot be left to the read: a sighting lasts one turn, so by
    # the time last week's turn is read back there is nothing left to say who
    # could see what while it was happening.

    def read_turn_events(self, since=None):
        """The whole log, oldest first, from turn `since` onwards."""
        raise NotImplementedError

    def write_turn_events(self, turn, entries):
        """Record what one resolution did, replacing that turn's entries."""
        raise NotImplementedError

    def read_events(self, number, since=None):
        """What this seat was told, oldest first, from turn `since` on."""
        raise NotImplementedError

    def write_events(self, number, turn, entries):
        """Record what this seat is told about one turn."""
        raise NotImplementedError

    # --- where the flags are
    #
    # Published for every player to read, whatever their visibility: that a
    # flag stands, whose it is, and - in a game that shows flags, or one that
    # is over - its square. Nothing about the unit carrying it is here - no
    # name, no type, no statistics - because those reach a player only
    # through their own view, and where a hidden flag was found is in the
    # record of the turn, under the seat that found it.

    def read_flags(self):
        """Every player's flag: `{player, x, y, standing}`, by player."""
        raise NotImplementedError

    def write_flags(self, entries):
        """Replace the published flags with these."""
        raise NotImplementedError

    # --- what a seat has met
    #
    # Sightings last one turn: an enemy not touched this turn is off your
    # board, and its type is out of your list of types. What you have already
    # been shown is a different thing from where it is now, and this is where
    # it is kept - the design of a type you have met, and the turn you met it
    # on. Positions are not in it and never will be.

    def read_known_types(self, number):
        """Every enemy type this seat has met, oldest sighting first."""
        raise NotImplementedError

    def write_known_types(self, number, entries):
        """Replace what this seat has met with `entries`."""
        raise NotImplementedError

    # --- the record of every turn
    #
    # A game is resolved to its end the moment every setup is committed, and
    # what anybody watches afterwards is this: for every turn, the board and
    # the units as the turn left them, the flags, what happened, what every
    # army knew and what every controller did. One record a turn, kept for
    # the life of the game, read back by number for the replay.

    def read_turn(self, turn):
        """One turn's record, or None if that turn was never recorded."""
        raise NotImplementedError

    def write_turn(self, turn, record):
        """Record one turn, replacing any record of that turn."""
        raise NotImplementedError

    def turn_numbers(self):
        """Every turn recorded, in order."""
        raise NotImplementedError
