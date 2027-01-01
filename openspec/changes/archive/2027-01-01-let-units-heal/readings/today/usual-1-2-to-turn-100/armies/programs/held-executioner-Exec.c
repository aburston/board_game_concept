/* the game's own hunter, as the catalogue gives it to a type that
 * hunts, with NEED the fare plus the attack of the type that runs it */
#include <unit.h>

/* hunter: walk at the nearest enemy flag, round my own units, and fight
 * whatever I walk into. I set out only when I can afford a step and the
 * strike that may follow it, so that I arrive able to fight; when I cannot,
 * or when my own units stand both ways round, I rest a turn.
 *
 * NEED is a step's fare plus my attack; target() is what I walk at. */

#define NEED 11

int way_x;      /* -1 west, 0 level, 1 east: towards the flag */
int way_y;      /* -1 north, 0 level, 1 south */
int row_gap;    /* how far along the row the flag is */
int col_gap;    /* how far down the column */

/* what I walk at: a square, or x below 0 when there is none left */
struct point target(void) { return enemy_flag(); }

/* a turn's rest: it costs nothing, and the way may be clear next turn */
_Noreturn void rest(void) { sleep(1); }

/* the step that ends my turn */
_Noreturn void step(int direction) { move(direction); halt(); }

/* is one of my own on the square? */
bool mine(int x, int y) { return map(x, y).kind == FRIEND; }

/* which way, and how far, is the flag from me? */
void aim(struct point flag) {
    struct point me = pos();
    row_gap = flag.x - me.x;
    col_gap = flag.y - me.y;
    way_x = sign(row_gap);
    way_y = sign(col_gap);
}

/* step along the row towards the flag, unless one of mine is there. On a
 * level row the square looked at is my own, which is mine, so the other
 * axis is tried instead. */
void try_row(void) {
    struct point me = pos();
    if (!mine(me.x + way_x, me.y)) step(way_x > 0 ? EAST : WEST);
}

/* step down the column towards the flag, unless one of mine is there */
void try_col(void) {
    struct point me = pos();
    if (!mine(me.x, me.y + way_y)) step(way_y > 0 ? SOUTH : NORTH);
}

int main(void) {
    if (energy() < NEED) rest();
    struct point flag = target();
    if (flag.x < 0) rest();                 /* nothing left to hunt */
    aim(flag);
    if (abs(row_gap) < abs(col_gap)) {      /* the shorter axis first */
        try_col();
        try_row();
    } else {
        try_row();
        try_col();
    }
    rest();                                 /* my own stand both ways: wait */
}
