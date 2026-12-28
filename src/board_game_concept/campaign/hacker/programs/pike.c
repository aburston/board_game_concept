#include <unit.h>

#define NEED 6          /* a step and a strike */

int main(void) {
    if (energy() < NEED) sleep(1);
    move(NORTH);
}
