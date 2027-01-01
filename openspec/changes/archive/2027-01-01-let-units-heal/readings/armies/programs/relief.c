#include <unit.h>

/* relief guard: I hold the square I began on and strike what steps onto
 * it. When my health is below HURT and the square behind me is free, I
 * step back onto it and rest there until I am whole, and then step forward
 * onto my own square again.
 *
 * FARE is my fare */

#define WHOLE 8
#define HURT 5
#define FARE 2

int ahead;      /* the way to the enemy's edge: 1 is south, -1 north */
int post_x, post_y, posted;
int healing;

_Noreturn void rest(void) { sleep(1); }

/* step onto a square and end my turn, if my army's map calls it unknown or
 * empty */
void careful_step(int x, int y, int direction) {
    int kind = map(x, y).kind;
    if (kind == UNKNOWN || kind == EMPTY) { move(direction); halt(); }
}

int main(void) {
    struct point me = pos();
    if (!posted) {
        post_x = me.x; post_y = me.y; posted = 1;
        ahead = me.y * 2 < extent().h ? 1 : -1;
    }
    int mine = health();
    if (mine < HURT) healing = 1;
    if (mine >= WHOLE) healing = 0;
    bool home = me.x == post_x && me.y == post_y;
    if (healing) {
        if (home && energy() >= FARE)
            careful_step(me.x, me.y - ahead, ahead > 0 ? NORTH : SOUTH);
        rest();
    }
    if (!home && energy() >= FARE)
        careful_step(post_x, post_y, ahead > 0 ? SOUTH : NORTH);
    hold();
    halt();
}
