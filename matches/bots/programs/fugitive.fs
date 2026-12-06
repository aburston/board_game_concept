\ fugitive: I carry the flag. Walk along my own edge row every turn I can
\ afford a step and a strike, turning at the edge of the board and away
\ from an enemy my army knows of within two columns; never leave the row.
\ My heading is kept in memory between turns.
\
\ need is my fare plus my attack
3 constant need

variable heading    \ 1 east, -1 west, 0 not yet chosen: east first

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;

\ the heading I have, or east before I have chosen one
: chosen ( -- h ) heading @ dup 0= if drop 1 then ;
\ is the square that way along my row on the board?
: on-board? ( h -- flag ) pos drop + dup -1 > swap extent drop < and ;
\ the heading turned away from an enemy within two columns, if my army
\ knows of one; otherwise as it was
: away ( h -- h' )
    nearest-enemy drop nip dup 0< if drop exit then
    pos drop - dup abs dup 3 < swap 0 > and if negate sign nip else drop then ;

energy need < if rest then
chosen dup on-board? 0= if negate then      \ turn at the edge
away dup heading !
0 > if east else west then step
