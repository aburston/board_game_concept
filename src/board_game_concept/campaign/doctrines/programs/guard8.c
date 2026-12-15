#include <unit.h>

/* guard: go at the nearest enemy my army knows of within two squares, when
 * I can afford the step and the strike; otherwise sleep a turn behind the
 * wall.
 *
 * NEED is my fare plus my attack */

#define NEED 8

/* a turn's rest, behind the wall */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* the way to a square so far along the row and down the column: the longer
 * leg first, down the column when it is the longer */
int toward(int dx, int dy) {
    if (abs(dx) < abs(dy)) return dy > 0 ? SOUTH : NORTH;
    return dx > 0 ? EAST : WEST;
}

int main(void) {
    if (energy() < NEED) rest();
    struct sighting enemy = nearest_enemy();
    if (enemy.x < 0) rest();                /* none known */
    if (enemy.d < 3) {                      /* within two squares */
        struct point me = pos();
        step(toward(enemy.x - me.x, enemy.y - me.y));
    }
    rest();
}
