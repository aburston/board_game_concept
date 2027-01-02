#include <unit.h>

/* stalker: run down my column to the far edge, then roam the squares my army
 * does not know, looking for whoever hits no harder than 1 - the one that gives the orders, as a rule - and go for
 * them when we know where they stand. Never onto a square one of my own
 * stands on, and never on purpose at anybody who can hit back.
 *
 * NEED is my fare plus my attack */

#define NEED 8

bool arrived;   /* whether I have been at the far edge */
int edge;       /* the row before their edge, learned on my first turn */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* a step that ends my turn, if there is a gap to close and the square is
 * clear of my own and of anybody strong */
void go(int x, int y, int way, int gap) {
    if (gap == 0) return;
    int kind = map(x, y).kind;
    if (kind == FRIEND || kind == OFF_BOARD) return;
    if (kind == ENEMY && enemy_at(x, y).attack > 1) return;
    move(way);
    halt();
}

/* towards a square, the longer leg first */
void walk(int x, int y) {
    struct point me = pos();
    int dx = x - me.x;
    int dy = y - me.y;
    if (abs(dx) > abs(dy)) {
        go(me.x + sign(dx), me.y, dx > 0 ? EAST : WEST, dx);
        go(me.x, me.y + sign(dy), dy > 0 ? SOUTH : NORTH, dy);
    } else {
        go(me.x, me.y + sign(dy), dy > 0 ? SOUTH : NORTH, dy);
        go(me.x + sign(dx), me.y, dx > 0 ? EAST : WEST, dx);
    }
}

int main(void) {
    if (energy() < NEED) rest();
    struct sighting enemy = nearest_enemy();
    if (enemy.x >= 0 && enemy_at(enemy.x, enemy.y).attack <= 1)
        walk(enemy.x, enemy.y);
    struct point me = pos();
    if (edge == 0) edge = me.y * 2 < extent().h ? extent().h - 2 : 1;
    if (me.y == edge) arrived = true;
    if (!arrived) walk(me.x, edge);
    struct sighting there = nearest_unknown();
    if (there.x >= 0) walk(there.x, there.y);
    rest();
}
