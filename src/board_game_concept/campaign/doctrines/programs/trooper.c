#include <unit.h>

/* trooper: do as the captain says - hold, take the enemy flag or meet the
 * nearest enemy - by the last order I heard, and never onto a square one of my
 * own stands on. Sent for a flag nobody has found, I look for it: down my column
 * to the far edge and then wherever nobody has looked. With too little energy
 * to step and strike I rest a turn.
 *
 * NEED is my fare plus my attack */

#define NEED 8

int order;      /* 0 until I am told anything */
int edge;       /* their edge, learned on my first turn: counted from 1 */
bool arrived;   /* whether I have been there */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* a step that ends my turn, if there is a gap to close that way and none of
 * my own is in it */
void go(int x, int y, int way, int gap) {
    if (gap == 0 || map(x, y).kind == FRIEND) return;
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

/* towards the flag, or where it may be */
void take(void) {
    struct point flag = enemy_flag();
    if (flag.x >= 0) walk(flag.x, flag.y);
    else if (flags_left() > 0) {
        struct point me = pos();
        if (me.y == edge - 1) arrived = true;
        if (!arrived) walk(me.x, edge - 1);
        struct sighting there = nearest_unknown();
        if (there.x >= 0) walk(there.x, there.y);
    }
}

int main(void) {
    if (edge == 0) edge = pos().y * 2 < extent().h ? extent().h : 1;
    struct message said = recv();
    if (said.ok) order = said.b;
    flush();
    if (energy() < NEED) rest();
    if (order == 2) take();
    if (order == 3) {
        struct sighting enemy = nearest_enemy();
        if (enemy.x >= 0) walk(enemy.x, enemy.y);
    }
    hold();
    halt();
}
