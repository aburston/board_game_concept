#include <unit.h>

/* advance: step towards the enemy's edge as a line, when I can afford the
 * step and the strike I may have to land on arriving, and never onto one
 * of my own. Whatever the step meets, it fights. When the enemy has no flag
 * left, when I stand on its edge already, or when one of mine stands in
 * front of me, I hold; when I cannot afford the step, I rest a turn.
 *
 * NEED is my fare plus my attack */

#define NEED 5

int ahead;      /* -1 north, 1 south: the way to their edge */

/* a turn's rest: the step may be affordable next turn */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* hold the line, as an order, so that the trace says so */
_Noreturn void stay(void) { hold(); halt(); }

int main(void) {
    if (flags_left() == 0) stay();          /* no enemy flag: hold the line */
    if (energy() < NEED) rest();
    struct point me = pos();
    if (ahead == 0)                         /* I start in my own half */
        ahead = me.y * 2 < extent().h ? 1 : -1;
    int kind = map(me.x, me.y + ahead).kind;
    if (kind == OFF_BOARD) stay();          /* on their edge already */
    if (kind == FRIEND) stay();             /* one of mine in front: wait */
    step(ahead > 0 ? SOUTH : NORTH);
}
