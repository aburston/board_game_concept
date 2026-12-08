#include <unit.h>

/* screen: walk to the frontier row in the column in front of the Keeps on
 * my side of the board, round my own units, and stand there. Written for
 * the default board, where the frontier rows are 3 and 4 and the Keeps
 * stand in columns 3 and 4; I strike nothing, so a step is all I need to
 * afford. */

#define NEED 1

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* stand where I am, as an order, so that the trace says so */
_Noreturn void stay(void) { hold(); halt(); }

/* the column in front of the Keeps on my side: 3 from the left half of
 * the board, 4 from the right */
int goal_x(void) { return pos().x < 4 ? 3 : 4; }

/* the frontier row on my side: 3 for the north half, 4 for the south, read
 * off where my flag stands */
int goal_y(void) { return my_flag().y < 4 ? 3 : 4; }

/* is one of mine on the square? */
bool mine(int x, int y) { return map(x, y).kind == FRIEND; }

/* along the row, unless I am in the column or one of mine stands in the
 * way */
_Noreturn void across(int dx) {
    if (dx == 0) stay();
    int way = sign(dx);
    struct point me = pos();
    if (mine(me.x + way, me.y)) stay();
    step(way > 0 ? EAST : WEST);
}

/* down the column, unless one of mine stands in the way: then across */
_Noreturn void along(int dx, int dy) {
    int way = sign(dy);
    struct point me = pos();
    if (mine(me.x, me.y + way)) across(dx);
    step(way > 0 ? SOUTH : NORTH);
}

int main(void) {
    if (energy() < NEED) rest();
    struct point me = pos();
    int dx = goal_x() - me.x;
    int dy = goal_y() - me.y;
    if (dy == 0) across(dx);
    along(dx, dy);
}
