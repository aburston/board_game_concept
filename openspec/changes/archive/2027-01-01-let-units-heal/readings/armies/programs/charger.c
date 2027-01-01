#include <unit.h>

/* charger: walk at the enemy flag, and rest only for the energy of a step
 * and a blow. It never leaves a fight.
 *
 * NEED is my fare plus my attack */

#define NEED 8

_Noreturn void rest(void) { sleep(1); }

/* step onto a square and end my turn, unless one of my own stands on it or
 * it is off the board. An enemy's square is stepped onto: that is a fight */
void fight_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind != FRIEND && kind != OFF_BOARD) { move(direction); halt(); }
}

/* a step towards a square: the longer gap first, then the other */
void walk_at(int x, int y) {
    struct point me = pos();
    int gap_x = x - me.x;
    int gap_y = y - me.y;
    if (abs(gap_x) < abs(gap_y)) {
        fight_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
        fight_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
    } else {
        fight_step(me.x + sign(gap_x), me.y, gap_x > 0 ? EAST : WEST);
        fight_step(me.x, me.y + sign(gap_y), gap_y > 0 ? SOUTH : NORTH);
    }
}

int main(void) {
    if (energy() < NEED) rest();
    struct point flag = enemy_flag();
    if (flag.x >= 0) walk_at(flag.x, flag.y);
    rest();
}
