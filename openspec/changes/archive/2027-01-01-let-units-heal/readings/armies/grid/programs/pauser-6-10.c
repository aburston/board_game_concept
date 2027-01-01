#include <unit.h>

/* pauser: walk at the enemy flag, and stop pressing a fight I am losing.
 * When my health is below HURT I am healing until I have WHOLE: I rest
 * where I stand, and step nowhere. Then I walk on. I do not stop for an
 * enemy that my next blow destroys.
 *
 * NEED is my fare plus my attack, FARE my fare, BLOW my attack */

#define WHOLE 10
#define HURT 6
#define NEED 8
#define FARE 3
#define BLOW 5

int ahead;      /* the way to the enemy's edge: 1 is south, -1 north */
int healing;

_Noreturn void rest(void) { sleep(1); }

/* step onto a square and end my turn, unless one of my own stands on it or
 * it is off the board. An enemy's square is stepped onto: that is a fight */
void fight_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind != FRIEND && kind != OFF_BOARD) { move(direction); halt(); }
}

/* step onto a square and end my turn, if my army's map calls it unknown or
 * empty: never onto an enemy I know of, one of my own, or off the board */
void careful_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind == UNKNOWN || kind == EMPTY) { move(direction); halt(); }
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
    struct point me = pos();
    if (ahead == 0) ahead = me.y * 2 < extent().h ? 1 : -1;
    int mine = health();
    if (mine < HURT) healing = 1;
    if (mine >= WHOLE) healing = 0;
    struct contact met = contact();
    if (met.x >= 0 && met.health <= BLOW) healing = 0;
    if (healing) {
        rest();
    }
    if (energy() < NEED) rest();
    struct point flag = enemy_flag();
    if (flag.x >= 0) walk_at(flag.x, flag.y);
    rest();
}
