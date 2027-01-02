/* unit.h - what a unit's program can see and do.
 *
 * Every function here is one word of the machine and costs what that word
 * costs; a sensor that answers more than one number returns a struct. A
 * square that is not there, a flag that is gone or not found and an enemy that is not
 * where you looked answer -1 in every field.
 */
#ifndef UNIT_H
#define UNIT_H

#include <stdbool.h>

/* the directions move() takes */
#define NORTH 1
#define EAST 2
#define SOUTH 3
#define WEST 4

/* what map() says a square holds: nothing known, nothing, one of mine, an
 * enemy, or no square at all */
#define UNKNOWN 0
#define EMPTY 1
#define FRIEND 2
#define ENEMY 3
#define OFF_BOARD 4

/* the longest sleep() a unit may take in one order */
#define MAX_SLEEP 100

struct point { int x; int y; };
struct size { int w; int h; };
struct sighting { int x; int y; int d; };
struct contact { int x; int y; int attack; int health; };
struct cell { int kind; int turn; };
struct enemy { int attack; int health; };
struct message { int a; int b; int c; bool ok; };

/* what I am and where I stand */
struct point pos(void);
int health(void);
int energy(void);
bool has_flag(void);
int me(void);
int turn(void);
struct size extent(void);
int dist(int x, int y);
struct point my_flag(void);
struct point enemy_flag(void);
int flag_supply(void);
int flags_left(void);
struct contact contact(void);

/* what my army knows of the board */
struct cell map(int x, int y);
struct enemy enemy_at(int x, int y);
struct sighting nearest_friend(void);
struct sighting nearest_enemy(void);
struct sighting nearest_unknown(void);

/* the radio: three words to one of my own, by name, or to "all" */
void say(const char *to, int a, int b, int c);
struct message recv(void);
void flush(void);

/* what I do this turn. halt() and sleep() end the turn's thinking */
void move(int direction);
void hold(void);
_Noreturn void sleep(int turns);
_Noreturn void halt(void);

/* arithmetic the machine does in one tick */
int abs(int n);
int sign(int n);
int min(int a, int b);
int max(int a, int b);

#endif
