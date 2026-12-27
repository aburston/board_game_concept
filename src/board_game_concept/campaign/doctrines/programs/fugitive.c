#include <unit.h>

/* fugitive: I carry the flag. Walk along my own edge row every turn I can
 * afford a step and a strike, turning at the edge of the board and away
 * from an enemy my army knows of within two columns; never leave the row,
 * and never step onto one of my own: I rest a turn and look again.
 * My heading is kept between turns.
 *
 * NEED is my fare plus my attack */

#define NEED 3

int heading;    /* 1 east, -1 west, 0 not yet chosen: east first */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* the heading I have, or east before I have chosen one */
int chosen(void) { return heading == 0 ? 1 : heading; }

/* is the square that way along my row on the board? */
bool on_board(int way) {
    int x = pos().x + way;
    return x > -1 && x < extent().w;
}

/* the heading turned away from an enemy within two columns, if my army
 * knows of one; otherwise as it was */
int away(int way) {
    struct sighting enemy = nearest_enemy();
    if (enemy.x < 0) return way;
    int gap = enemy.x - pos().x;
    if (abs(gap) < 3 && gap != 0) return -sign(gap);
    return way;
}

/* is the next square that way along my row held by one of my own? */
bool mine(int way) {
    struct point me = pos();
    return map(me.x + way, me.y).kind == FRIEND;
}

int main(void) {
    if (energy() < NEED) rest();
    int way = chosen();
    if (!on_board(way)) way = -way;         /* turn at the edge */
    way = away(way);
    heading = way;
    if (mine(way)) rest();                  /* one of mine: wait for it */
    step(way > 0 ? EAST : WEST);
}
