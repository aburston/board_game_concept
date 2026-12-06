\ the game's own hunter, as the catalogue gives it to a type that hunts,
\ with need the fare plus the attack of the type that runs it
11 constant need
: target ( -- x y ) enemy-flag ;
\ hunter: walk at the nearest enemy flag, round my own units, and fight
\ whatever I walk into. I set out only when I can afford a step and the
\ strike that may follow it, so that I arrive able to fight; when I cannot,
\ or when my own units stand both ways round, I rest a turn.
\
\ need is a step's fare plus my attack; target is what I walk at

variable way-x      \ -1 west, 0 level, 1 east: towards the flag
variable way-y      \ -1 north, 0 level, 1 south
variable row-gap    \ how far along the row the flag is
variable col-gap    \ how far down the column

: rest ( -- ) 1 sleep ;
: step ( dir -- ) move halt ;

\ is one of my own on the square? a level axis looks at my own square,
\ which is mine, so it answers yes and the other axis is tried
: mine? ( x y -- flag ) map drop friend = ;
: row-clear? ( -- flag ) pos swap way-x @ + swap mine? 0= ;
: col-clear? ( -- flag ) pos way-y @ + mine? 0= ;
: row-step ( -- ) way-x @ 0 > if east else west then step ;
: col-step ( -- ) way-y @ 0 > if south else north then step ;

\ which way, and how far, is the flag from me?
: aim ( fx fy -- ) pos rot swap - col-gap ! - row-gap !
    row-gap @ sign way-x !  col-gap @ sign way-y ! ;

energy need < if rest then
target dup 0< if 2drop rest then        \ nothing left to hunt
aim
row-gap @ abs col-gap @ abs < if        \ the shorter axis first
    col-clear? if col-step then
    row-clear? if row-step then
else
    row-clear? if row-step then
    col-clear? if col-step then
then
rest                                    \ my own stand both ways: wait
