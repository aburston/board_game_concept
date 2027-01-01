"""The board as an army knows it: one map per player, shared by its units.

A square becomes known because a friendly unit stood on it, fought on it or
saw it, and what the army knows is the sum of what its units have touched and
seen - kept in step across the army for free, because the radio that would
carry it costs nothing to run when it carries facts. What it does not carry
is intent; that is what `SAY` is for.

Most units sense nothing at a distance. One of a type with sight sees every
square within that many steps of its own when a turn has been resolved, and
nothing blocks it. Seeing tells where an enemy stands and not what it is: the
design of a unit that is only seen is known where the army has fought a unit
of its type, and not otherwise.

The map keeps two things with a turn stamp: the squares friendly units have
stood on or seen empty, and the enemies they have fought or seen, with the
design contact revealed. Friends are not kept, because where the army stands
is read off the board each turn; the map is memory, and the board is the
present.
"""

from .program import MAP_EMPTY, MAP_ENEMY, MAP_UNKNOWN


def within(x, y, steps, size_x, size_y):
    """The squares of the board within so many steps of one, which is not
    among them, row by row."""
    return [(x + across, y + down)
            for down in range(-steps, steps + 1)
            for across in range(abs(down) - steps, steps - abs(down) + 1)
            if (across or down)
            and 0 <= x + across < size_x and 0 <= y + down < size_y]


class ArmyMap:

    def __init__(self):
        # square -> the last turn a friendly unit stood on it or saw it empty
        self.visited = {}
        # square -> (turn, attack, health) of the enemy met or seen there.
        # One that was seen, of a type the army has not fought, has -1 for
        # both: it is known to stand there and not what it is
        self.enemies = {}
        # the enemy types this army has fought, each by its owner and its
        # name. Kept only by an army that fields a unit that sees, which is
        # the only army that is ever asked what a unit it has not touched is
        self.met = set()

    def observe(self, units, player_number, turn, size_x=None, size_y=None):
        """Update from the board as a turn left it.

        Every friendly unit that fought this turn tells the map where the
        enemy it met is standing now and what it is built with; every
        friendly unit standing on a square tells the map the square is
        theirs, which also clears any enemy once recorded there; and every
        friendly unit that sees tells it what stands on each square within
        its sight, and which of them are empty.
        """
        mine = [unit for unit in units
                if unit.player is not None
                and unit.player.number == player_number]
        # a unit that has fallen reports nothing more. Its contacts are never
        # cleared, since clearing is done to the units on the board, and a
        # dead unit re-reporting the enemy that killed it every turn kept a
        # finished game from ever repeating its state
        standing = [unit for unit in mine
                    if not unit.destroyed and unit.on_board]
        sees = any(unit.type_sight > 0 for unit in mine)
        for unit in standing:
            for seen in unit.seen_by:
                if seen.player is None or seen.player.number == player_number:
                    continue
                if seen.destroyed or not seen.on_board:
                    continue
                self.enemies[(seen.x, seen.y)] = (
                    turn, seen.type_attack, seen.type_health)
        if sees:
            # what the army has fought, the fallen of either side among them:
            # a type is met by fighting a unit of it, whoever is left. Said
            # before anything is seen, so that a type first met on this turn
            # is known when another unit of it is seen on it
            for unit in mine:
                for seen in unit.seen_by:
                    if (seen.player is not None
                            and seen.player.number != player_number):
                        self.met.add((seen.player.number, seen.type_name))
        for unit in standing:
            self.visited[(unit.x, unit.y)] = turn
            self.enemies.pop((unit.x, unit.y), None)
        if sees:
            self._see(units, standing, player_number, turn, size_x, size_y)

    def _see(self, units, standing, player_number, turn, size_x, size_y):
        """Write what the standing units that see have in sight: an enemy
        standing on a square within it, and each square there that no enemy
        stands on, which forgets an enemy remembered on it.

        A unit sees asleep or awake and whatever it did, and pays nothing
        for it; one that fell this turn is not standing, and sees nothing.
        What is seen wakes nobody and is no contact: nothing here touches a
        unit, and a sighting is told to nobody but this map.
        """
        enemies_on = {}
        for unit in units:
            if (unit.player is None or unit.player.number == player_number
                    or unit.destroyed or not unit.on_board):
                continue
            enemies_on.setdefault((unit.x, unit.y), []).append(unit)
        friends = {(unit.x, unit.y) for unit in standing}
        for unit in standing:
            if unit.type_sight <= 0:
                continue
            for square in within(unit.x, unit.y, unit.type_sight,
                                 size_x, size_y):
                if square in friends:
                    # one of my own stands there, which is said above
                    continue
                enemies = enemies_on.get(square)
                if not enemies:
                    self.visited[square] = turn
                    self.enemies.pop(square, None)
                    continue
                # one enemy to a square, but for a square left shared; then
                # the one that comes first by owner and name, so that what
                # is written does not turn on the order units are held in
                seen = min(enemies, key=lambda other: (other.player.number,
                                                       other.name))
                known = (seen.player.number, seen.type_name) in self.met
                self.enemies[square] = (
                    turn,
                    seen.type_attack if known else -1,
                    seen.type_health if known else -1)

    def at(self, x, y, turn=None):
        """`(kind, turn, attack, health)` for a square, friends aside."""
        met = self.enemies.get((x, y))
        if met is not None:
            return (MAP_ENEMY, met[0], met[1], met[2])
        seen = self.visited.get((x, y))
        if seen is not None:
            return (MAP_EMPTY, seen, -1, -1)
        return (MAP_UNKNOWN, -1, -1, -1)

    def enemy_squares(self):
        return list(self.enemies)

    def record(self):
        """The map as plain data, in a settled order, for storing and hashing.

        The types the army has fought are written only where there are some,
        and there are none for an army with nothing that sees: its map is
        recorded as it was before anything saw.
        """
        record = {
            'visited': [[x, y, turn] for (x, y), turn
                        in sorted(self.visited.items())],
            'enemies': [[x, y, turn, attack, health]
                        for (x, y), (turn, attack, health)
                        in sorted(self.enemies.items())],
        }
        if self.met:
            record['met'] = [[owner, name] for owner, name in sorted(self.met)]
        return record

    @classmethod
    def from_record(cls, record):
        made = cls()
        for x, y, turn in (record or {}).get('visited', []):
            made.visited[(int(x), int(y))] = int(turn)
        for x, y, turn, attack, health in (record or {}).get('enemies', []):
            made.enemies[(int(x), int(y))] = (int(turn), int(attack),
                                              int(health))
        for owner, name in (record or {}).get('met') or []:
            made.met.add((int(owner), str(name)))
        return made
