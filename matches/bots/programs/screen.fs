\ screen: walk to the frontier row in the column in front of the Keeps on my
\ side of the board, round my own units, and stand there. Written for the
\ default board, where the frontier rows are 3 and 4 and the Keeps stand in
\ columns 3 and 4; I strike nothing, so a step is all I need to afford.
1 constant need

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;
: stay ( -- ) hold halt ;

\ the column in front of the Keeps on my side: 3 from the left half of the
\ board, 4 from the right
: goal-x ( -- x ) pos drop 4 < if 3 else 4 then ;
\ the frontier row on my side: 3 for the north half, 4 for the south, read
\ off where my flag stands
: goal-y ( -- y ) my-flag nip 4 < if 3 else 4 then ;
\ is one of mine on the square?
: mine? ( x y -- flag ) map drop friend = ;

\ along the row, unless I am in the column or one of mine stands in the way
: across ( dx -- )
    dup 0= if drop stay then
    sign dup pos drop + pos nip mine? if drop stay then
    0 > if east else west then step ;
\ down the column, unless one of mine stands in the way: then across
: along ( dx dy -- )
    sign dup pos nip + pos drop swap mine? if drop across then
    nip 0 > if south else north then step ;

energy need < if rest then
goal-x pos drop -  goal-y pos nip -         \ dx dy
dup 0= if drop across then
along
