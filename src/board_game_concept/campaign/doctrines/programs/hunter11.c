/* the game's own hunter, as the catalogue gives it to a type that
 * hunts, with NEED the fare plus the attack of the type that runs it */
#include <unit.h>

/* hunter: walk at the nearest enemy flag my army knows of, round my own
 * units, and fight whatever I walk into. While none has been found I look for
 * one: across the board down my own column, then wherever nobody has looked.
 * I set out only when I can afford a step and the strike that may follow it,
 * so that I arrive able to fight; when I cannot, or when my own units stand
 * both ways round, I rest a turn.
 *
 * NEED is a step's fare plus my attack; target() is what I walk at. */

#define NEED 11
#define PATIENCE 4      /* turns I wait behind my own before I go round */

int way_x;      /* -1 west, 0 level, 1 east: towards the flag */
int way_y;      /* -1 north, 0 level, 1 south */
int row_gap;    /* how far along the row the flag is */
int col_gap;    /* how far down the column */
int ahead;      /* -1 north, 1 south: the way to their edge */
int waited;     /* turns I have stood behind my own while looking */
bool crossed;   /* have I looked down my own column? */

/* what I walk at: a square, or x below 0 when I know of none */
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

/* where I look while no flag has been found: the far end of my own column,
 * then the nearest square my army knows nothing of */
struct point search(void) {
    struct point goal = pos();
    int far = extent().h - 1;
    if (ahead == 0) ahead = goal.y * 2 < far ? 1 : -1;
    int edge = ahead > 0 ? far : 0;
    if (goal.y == edge || waited > PATIENCE) crossed = true;
    if (crossed) {
        struct sighting unknown = nearest_unknown();
        goal.x = unknown.x;
        goal.y = unknown.y;
    } else {
        goal.y = edge;
        waited++;                           /* forgotten when I step */
    }
    return goal;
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
    if (!mine(me.x, me.y + way_y)) {
        waited = 0;
        step(way_y > 0 ? SOUTH : NORTH);
    }
}

int main(void) {
    if (energy() < NEED) rest();
    struct point flag = target();
    if (flag.x < 0) {
        if (flags_left() == 0) rest();      /* nothing left to hunt */
        flag = search();
        if (flag.x < 0) rest();             /* nowhere left to look */
    }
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
