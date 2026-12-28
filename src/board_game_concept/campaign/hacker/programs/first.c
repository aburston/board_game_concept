#include <unit.h>

/* This is a unit's program. main() runs once every turn, and move() gives
 * the unit its order for that turn. */

#define NEED 3          /* a step costs 1 energy, and my strike 2 */

int main(void) {
    if (energy() < NEED) {
        sleep(1);       /* too tired: rest for a turn, and stop here */
    }
    move(NORTH);        /* a step up the board, towards the enemy */
}
