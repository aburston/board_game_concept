#include <unit.h>

/* moving guard: stand where the enemy nearest me will step next on its way to my
 * flag. A unit that walks at a flag takes the longer leg first, and the row
 * when the legs are equal, so its next square can be told from where it
 * stands. I go onto that square when it is beside me, and toward it when it
 * is not; when I stand on it I wait there. With no enemy known I go back
 * to the square I began on. I never step onto one of my own.
 *
 * NEED is my fare plus my attack */

#define NEED 7

int post_x, post_y, posted;     /* the square I began on */

/* a turn's rest */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* the way to a square so far along the row and down the column: the longer
 * leg first, the row when they are equal */
int toward(int dx, int dy) {
    if (abs(dx) < abs(dy)) return dy > 0 ? SOUTH : NORTH;
    return dx > 0 ? EAST : WEST;
}

/* is the next square that way held by one of my own? */
bool mine(int way) {
    struct point me = pos();
    if (way == NORTH || way == SOUTH)
        return map(me.x, me.y + (way == SOUTH ? 1 : -1)).kind == FRIEND;
    return map(me.x + (way == EAST ? 1 : -1), me.y).kind == FRIEND;
}

int main(void) {
    struct point me = pos();
    if (!posted) { post_x = me.x; post_y = me.y; posted = 1; }
    int to_x = post_x;
    int to_y = post_y;
    struct sighting enemy = nearest_enemy();
    struct point flag = my_flag();
    if (enemy.x >= 0 && flag.x >= 0) {
        /* where it will step, walking at my flag */
        int dx = flag.x - enemy.x;
        int dy = flag.y - enemy.y;
        to_x = enemy.x;
        to_y = enemy.y;
        if (abs(dx) < abs(dy)) to_y += sign(dy);
        else to_x += sign(dx);
    }
    if (to_x == me.x && to_y == me.y) { hold(); halt(); }
    if (energy() < NEED) rest();
    int way = toward(to_x - me.x, to_y - me.y);
    if (mine(way)) rest();
    step(way);
}
