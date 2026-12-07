\ guard: go at the nearest enemy my army knows of within two squares, when I
\ can afford the step and the strike; otherwise sleep a turn behind the wall.
\
\ need is my fare plus my attack
8 constant need

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;

\ how far along the row and down the column the enemy is from me
: delta ( ex ey -- dx dy ) pos rot swap - rot rot - swap ;
\ the longer leg first: down the column when it is the longer
: toward ( dx dy -- dir )
    over abs over abs < if nip 0 > if south else north then
    else drop 0 > if east else west then then ;

energy need < if rest then
nearest-enemy dup 0< if drop 2drop rest then   \ none known
3 < if delta toward step then                   \ within two squares
2drop rest
