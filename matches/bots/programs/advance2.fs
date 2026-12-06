\ advance: step towards the enemy's edge as a line, when I can afford the
\ step and the strike I may have to land on arriving, and never onto one of
\ my own. Whatever the step meets, it fights. When the enemy has no flag to
\ go at, when I stand on its row already, or when one of mine stands in
\ front of me, I hold; when I cannot afford the step, I rest a turn.
\
\ need is my fare plus my attack
2 constant need

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;
: stay ( -- ) hold halt ;

\ which way the enemy's edge lies from my row: -1 north, 0 level, 1 south
: forward ( fy -- s ) pos nip - sign ;
\ is one of mine on the square in front of me, that way?
: mine-ahead? ( s -- flag ) pos rot + map drop friend = ;

enemy-flag nip dup 0< if drop stay then     \ no enemy flag: hold the line
energy need < if drop rest then
forward dup 0= if drop stay then            \ on their row already
dup mine-ahead? if drop stay then           \ one of mine in front: wait
0 > if south else north then step
