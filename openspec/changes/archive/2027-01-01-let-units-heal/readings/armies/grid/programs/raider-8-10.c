#include <unit.h>

/* raider: walk at the enemy flag, and leave a fight I am losing. When my
 * health is below HURT I am healing until I am whole: while an enemy is
 * known within two squares of me I step away from it, toward my own edge
 * first and then to the side, and where none is I rest. Whole again, I
 * walk on. I do not leave an enemy that my next blow destroys.
 *
 * NEED is my fare plus my attack, FARE my fare, BLOW my attack */

#define WHOLE 10
#define HURT 8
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
        struct sighting enemy = nearest_enemy();
        if (enemy.x >= 0 && enemy.d <= 2 && energy() >= FARE) {
            careful_step(me.x, me.y - ahead, ahead > 0 ? NORTH : SOUTH);
            if (enemy.x <= me.x) careful_step(me.x + 1, me.y, EAST);
            if (enemy.x >= me.x) careful_step(me.x - 1, me.y, WEST);
        }
        rest();
    }
    if (energy() < NEED) rest();
    struct point flag = enemy_flag();
    if (flag.x >= 0) walk_at(flag.x, flag.y);
    rest();
}
