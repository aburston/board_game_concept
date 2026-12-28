#include <unit.h>

/* captain: tell the troopers what to do, every turn, and hold. When the
 * nearest enemy my army knows of is within NEAR of my flag they are to meet
 * it; from turn GO they are to take the enemy flag; and until then, to hold.
 *
 * An order is the second number of a message: 1 hold, 2 take their flag,
 * 3 meet the enemy */

#define NEAR 3
#define GO 12

int main(void) {
    struct sighting enemy = nearest_enemy();
    struct point flag = my_flag();
    int order = turn() >= GO ? 2 : 1;
    if (enemy.x >= 0
        && abs(enemy.x - flag.x) + abs(enemy.y - flag.y) <= NEAR) order = 3;
    say("all", 0, order, 0);
    hold();
    halt();
}
