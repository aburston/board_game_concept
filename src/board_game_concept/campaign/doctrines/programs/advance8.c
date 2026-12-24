#include <unit.h>

/* advance: step towards the enemy's edge as a line, when I can afford the
 * step and the strike I may have to land on arriving, and never onto one
 * of my own. Whatever the step meets, it fights. When the enemy has no flag
 * to go at, when I stand on its row already, or when one of mine stands in
 * front of me, I hold; when I cannot afford the step, I rest a turn.
 *
 * NEED is my fare plus my attack */

#define NEED 8

/* a turn's rest: the step may be affordable next turn */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* hold the line, as an order, so that the trace says so */
_Noreturn void stay(void) { hold(); halt(); }

/* which way the enemy's edge lies from my row: -1 north, 0 level, 1 south */
int forward(int flag_y) { return sign(flag_y - pos().y); }

/* is one of mine on the square in front of me, that way? */
bool mine_ahead(int way) {
    struct point me = pos();
    return map(me.x, me.y + way).kind == FRIEND;
}

int main(void) {
    struct point flag = enemy_flag();
    if (flag.y < 0) stay();                 /* no enemy flag: hold the line */
    if (energy() < NEED) rest();
    int way = forward(flag.y);
    if (way == 0) stay();                   /* on their row already */
    if (mine_ahead(way)) stay();            /* one of mine in front: wait */
    step(way > 0 ? SOUTH : NORTH);
}
