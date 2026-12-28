#include <unit.h>

/* marshal: keep the troopers at home, telling them what to do every turn,
 * and hold. When the nearest enemy my army knows of is within NEAR of my
 * flag they are to meet it, and otherwise to hold.
 *
 * An order is the second number of a message: 1 hold, 3 meet the enemy */

#define NEAR 4

int main(void) {
    struct sighting enemy = nearest_enemy();
    struct point flag = my_flag();
    int order = 1;
    if (enemy.x >= 0
        && abs(enemy.x - flag.x) + abs(enemy.y - flag.y) <= NEAR) order = 3;
    say("all", 0, order, 0);
    hold();
    halt();
}
