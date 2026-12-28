#include <unit.h>

/* trooper: do as the captain says - hold, take the enemy flag or meet the
 * nearest enemy - by the last order I heard, and never onto a square one of my
 * own stands on. With too little energy to step and strike I rest a turn.
 *
 * NEED is my fare plus my attack */

#define NEED 8

int order;      /* 0 until I am told anything */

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

int main(void) {
    struct message said = recv();
    if (said.ok) order = said.b;
    flush();
    if (energy() < NEED) rest();
    if (order == 2) walk(enemy_flag().x, enemy_flag().y);
    if (order == 3) {
        struct sighting enemy = nearest_enemy();
        if (enemy.x >= 0) walk(enemy.x, enemy.y);
    }
    hold();
    halt();
}
