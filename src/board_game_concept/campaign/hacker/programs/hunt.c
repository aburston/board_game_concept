#include <unit.h>

#define NEED 7          /* a step, a strike and the thought before them */

/* step onto a square and stop, unless one of my own is on it */
#define TRY(way, x, y) if (map(x, y).kind != FRIEND) { move(way); halt(); }

/* walk at the enemy flag, the longer way first. It is carried along the top
 * row, so up is never the wrong way */
int main(void) {
    if (energy() < NEED) sleep(1);
    struct point me = pos();
    int across = enemy_flag().x - me.x;
    int side = sign(across);
    if (abs(across) < me.y) {
        TRY(NORTH, me.x, me.y - 1)
        if (side != 0) TRY(side > 0 ? EAST : WEST, me.x + side, me.y)
    } else {
        TRY(side > 0 ? EAST : WEST, me.x + side, me.y)
        if (me.y > 0) TRY(NORTH, me.x, me.y - 1)
    }
}
