#include <unit.h>

/* guard: go at the nearest enemy my army knows of within two squares, when
 * I can afford the step and the strike, and never onto a square one of my own
 * stands on; otherwise sleep a turn behind the wall.
 *
 * NEED is my fare plus my attack */

#define NEED 8

/* a turn's rest, behind the wall */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* the way to a square so far along the row and down the column: the longer
 * leg first, down the column when it is the longer */
int toward(int dx, int dy) {
    if (abs(dx) < abs(dy)) return dy > 0 ? SOUTH : NORTH;
    return dx > 0 ? EAST : WEST;
}

/* is the next square that way held by one of my own? Whoever is in a square
 * is fought, and it may be the one that carries our flag */
bool mine(int way) {
    struct point me = pos();
    if (way == NORTH || way == SOUTH)
        return map(me.x, me.y + (way == SOUTH ? 1 : -1)).kind == FRIEND;
    return map(me.x + (way == EAST ? 1 : -1), me.y).kind == FRIEND;
}

int main(void) {
    if (energy() < NEED) rest();
    struct sighting enemy = nearest_enemy();
    if (enemy.x < 0) rest();                /* none known */
    if (enemy.d < 3) {                      /* within two squares */
        struct point me = pos();
        int way = toward(enemy.x - me.x, enemy.y - me.y);
        if (mine(way)) rest();              /* one of mine: wait for it */
        step(way);
    }
    rest();
}
