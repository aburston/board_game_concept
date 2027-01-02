#include <unit.h>

#define NEED 7          /* a step, a strike and the thought before them */

/* step onto a square and stop, unless one of my own is on it */
#define TRY(way, x, y) if (map(x, y).kind != FRIEND) { move(way); halt(); }

/* find the enemy flag and walk at it. Nobody tells me where it is until one of
 * us has seen it, so until then I walk up my own column, and from the top row I
 * go wherever none of us has looked */
int main(void) {
    if (energy() < NEED) sleep(1);
    struct point me = pos();
    struct point goal = enemy_flag();       /* x is -1 while none is found */
    if (goal.x < 0) {
        if (me.y > 0) TRY(NORTH, me.x, me.y - 1)
        struct sighting dark = nearest_unknown();
        if (dark.x < 0) sleep(1);
        goal.x = dark.x;
        goal.y = dark.y;
    }
    int across = goal.x - me.x;
    int up = goal.y - me.y;
    int side = sign(across);
    int ahead = sign(up);
    if (abs(across) < abs(up)) {
        TRY(ahead > 0 ? SOUTH : NORTH, me.x, me.y + ahead)
        if (side != 0) TRY(side > 0 ? EAST : WEST, me.x + side, me.y)
    } else {
        TRY(side > 0 ? EAST : WEST, me.x + side, me.y)
        if (ahead != 0) TRY(ahead > 0 ? SOUTH : NORTH, me.x, me.y + ahead)
    }
}
