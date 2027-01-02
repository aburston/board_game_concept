# web-interface Specification

## Purpose

Playing the game in a browser.

One page, and a client of the same contract every other client uses. It is
described here as behaviour rather than as appearance: what a person must be
able to find out and do, and which of the game's rules the interface is
responsible for making visible rather than leaving to be discovered.

Three of those rules are invisible at a command line until they have already
cost somebody a turn - what a move costs, that a unit given no order recovers
a point, and that an enemy dropping off the board is `visibility` working
rather than a defect. Showing them is the interface's job, and stating that
here is what keeps it from being dropped as decoration.

Nothing here relaxes what a session may see. The interface draws the view it
is given, and that view is already limited to what `visibility` allows.

## Requirements

### Requirement: The Interface Is A Client Of The Served Contract

The system SHALL serve a web interface that reaches the game only through the
same contract any other client uses, and SHALL NOT give it a route, a
response or a piece of state that is not equally available to another client.

Nothing the interface does SHALL be carried out by anything but the commands
and the views the contract already defines. Where the interface cannot express
something, that is a gap in the contract rather than a reason for a private
route.

#### Scenario: Every action is a contract action

- **WHEN** the interface deploys a unit, orders a move or commits a turn
- **THEN** it does so through the same command and the same endpoint a
  command-line role uses

#### Scenario: No private state

- **WHEN** the interface draws a board, a list of units or a set of orders
- **THEN** everything it draws came from a view the contract offers
- **AND** no part of it came from a route serving the interface alone

#### Scenario: The same game from two clients

- **WHEN** a game is played partly through the interface and partly through a
  command-line role
- **THEN** each sees what the other did
- **AND** neither is in a state the other cannot read

### Requirement: A Person Finds And Joins A Game From A Lobby

The system SHALL present a lobby listing the games that exist, and for each
the seats it holds, which are taken and by whom, and which are open. A person
SHALL be able to take an open seat from the lobby, and to return to a game
they already hold a seat in.

The lobby SHALL show how many seats are still open in a game that is being set
up, so that a person can see whether it is waiting for them.

An open seat SHALL be offered to every account that may hold one - a registered
player and the administrator alike - and SHALL be withheld only from the
observer, which holds no seat in any game. The lobby SHALL decide what to offer
by whether the account may take the seat, and not by the kind of account it is
looking at.

A seat the administrator holds SHALL be shown, entered and played through the
same screens as any other seat, and the administrator's own screens - creating
a game, setting one up, watching one - SHALL be offered beside them rather than
in place of them.

#### Scenario: Seeing the games

- **WHEN** the lobby is shown
- **THEN** every game is listed with its state and its seats
- **AND** each seat says whether it is taken and by whom

#### Scenario: Taking a seat

- **WHEN** an open seat is taken from the lobby
- **THEN** the person holds that seat
- **AND** they are brought to that game

#### Scenario: Returning to a game

- **WHEN** a person holding a seat opens the lobby
- **THEN** the games they hold a seat in are shown as theirs
- **AND** they may return to any of them

#### Scenario: A seat taken while it was being looked at

- **WHEN** a seat is taken by somebody else and then taken from the lobby
- **THEN** the refusal is reported
- **AND** the lobby shows the seat as taken

#### Scenario: The administrator is offered an open seat

- **WHEN** the administrator opens the lobby on a game being set up with an open
  seat
- **THEN** that seat is offered to be taken
- **AND** taking it brings them to that seat as it would anybody

#### Scenario: The observer is offered none

- **WHEN** the observer opens the lobby on a game with an open seat
- **THEN** no seat is offered to be taken
- **AND** the game may still be watched

#### Scenario: Playing and administering from one lobby

- **WHEN** the administrator holds a seat in a game the lobby lists
- **THEN** the game is shown as theirs and the seat may be played
- **AND** the administrator's own way into that game is offered as well

### Requirement: A New Game Is Offered The Next Free Number

The system SHALL offer, when a game is made, the lowest number no game in the
lobby has, counting from 1, and SHALL offer it again as soon as a game has
been made.

It is the offer the setup screen makes for a seat, for the same reason: the
number of the next game is one the lobby already knows, and typing it was a
chance to collide with a game that exists — which is refused, after the form
has been sent. The lowest free rather than one past the highest, so a number
no game has any longer is offered again rather than left as a gap.

What is offered SHALL be a suggestion and not a limit: a number typed over it
SHALL be the number the game is made with, and SHALL be kept while the lobby
is drawn again.

#### Scenario: The first game

- **WHEN** the lobby lists no games
- **THEN** the number offered is 1

#### Scenario: One game after another

- **WHEN** a game is made
- **THEN** the number offered is the next one free

#### Scenario: A number the administrator chose instead

- **WHEN** a number is typed over the one offered and the game is made
- **THEN** the game has the number that was typed
- **AND** the number offered next is again the lowest that is free

#### Scenario: A number half-typed when the lobby is drawn again

- **WHEN** a number is typed and the lobby is drawn again before it is sent
- **THEN** the number is still as it was typed

### Requirement: A Seat Is Carried In The Address

The system SHALL identify which seat the interface is playing by the address
being viewed, and SHALL NOT hold it as a state that the whole interface
shares.

Two views of the interface open at once SHALL be able to play two different
seats without either disturbing the other. An address naming a seat SHALL
bring a person back to that seat of that game.

#### Scenario: Two seats at once

- **WHEN** one person holding two seats in a game opens each seat's address
- **THEN** each shows that seat's own board, orders and uncommitted work
- **AND** acting in one does not change what the other shows

#### Scenario: Returning by address

- **WHEN** an address naming a game and a seat is opened again
- **THEN** the interface shows that seat of that game

#### Scenario: A seat that is not held

- **WHEN** an address names a seat the person does not hold
- **THEN** the refusal is reported
- **AND** no board of that seat is shown

### Requirement: The Armoury Shows What A Design Costs As It Is Designed

The system SHALL let a player design unit types and deploy units from them
during setup, and SHALL show the cost of a design as it is being chosen rather
than only when it is refused.

It SHALL show the player's budget, what they have spent and what is left, and
SHALL show which of their types they can still afford to deploy.

#### Scenario: The cost moves with the design

- **WHEN** a type's attack, health, energy or compute is being chosen
- **THEN** the cost shown is the sum of the four as currently chosen

#### Scenario: The budget is shown before it is spent

- **WHEN** the armoury is shown
- **THEN** the player's budget, spend and remainder are shown
- **AND** each type says whether another unit of it is affordable

#### Scenario: A deployment that cannot be afforded

- **WHEN** a unit is deployed that the remaining budget cannot pay for
- **THEN** the refusal is shown against the deployment
- **AND** the budget and the board are unchanged

#### Scenario: A type that can never be deployed

- **WHEN** a type is defined that costs more than the player's whole budget
- **THEN** it is defined, since defining is free
- **AND** it is shown as unaffordable rather than as deployable

### Requirement: A Half-Made Choice Survives A Redraw

The interface draws every screen again from one state object whenever anything
changes, so a choice held only in the page is thrown away by work done beside
it. The system SHALL keep a choice that is still being used where a redraw
cannot lose it, so that using one form does not empty another.

The type a unit is being deployed from SHALL be kept as it was left, so that
several units of one type can be placed without choosing it again for each.

A board size that has been typed and not yet sent SHALL be kept while seats are
registered and removed, and SHALL go back to reading the board once a size has
been accepted.

A seat number typed over the one the interface offers SHALL be kept the same
way, and SHALL go back to being offered once a seat has been registered.

#### Scenario: Deploying several units of one type

- **WHEN** a unit is deployed and the screen is drawn again
- **THEN** the chooser still names the type that was deployed
- **AND** the next square deploys another unit of it

#### Scenario: A type that is no longer offered

- **WHEN** the chooser was left on a type the seat no longer has
- **THEN** it falls back to the first type offered

#### Scenario: Registering a seat with a size half-typed

- **WHEN** a width and height are typed and a seat is registered or removed before they are sent
- **THEN** the width and height are still as they were typed

#### Scenario: A size that has been accepted

- **WHEN** a board size is sent and accepted
- **THEN** the fields show the size the board now is

#### Scenario: A seat number typed over the one offered

- **WHEN** a seat number is typed and the board is sized before it is sent
- **THEN** the number is still as it was typed

### Requirement: A New Seat Is Offered The Next Free Number

The system SHALL offer, when a seat is registered, the lowest player number
that no seat in the game holds, counting from 1, and SHALL offer it again as
soon as a seat has been registered.

Registering four seats meant typing 1, 2, 3 and 4 — four numbers the screen
already knew, and four chances to type a number nobody meant to register.

The lowest free number rather than one past the highest: a game a seat has
been removed from has a gap, and the next seat registered fills it rather than
leaving the numbering with a hole in it for the rest of the game. The number
offered SHALL be one a seat may have, so the administrator's own number and
the observer's are never offered.

#### Scenario: The first seat of a new game

- **WHEN** a game has no seats registered
- **THEN** the number offered is 1

#### Scenario: One seat after another

- **WHEN** a seat is registered
- **THEN** the number offered is the next one free

#### Scenario: A gap left by a seat that was removed

- **WHEN** a seat is removed from the middle of the numbering
- **THEN** the number offered is that seat's, rather than one past the highest

#### Scenario: A number the administrator chose instead

- **WHEN** a number is typed over the one offered and registered
- **THEN** the seat has the number that was typed
- **AND** the number offered next is again the lowest that is free

### Requirement: The Deploy Board Greys Out Where A Seat May Not Place

While a seat is deploying units, the system SHALL draw the squares that seat
may not place in as greyed out, reading the allowed area from the contract
rather than working the rule out itself, and SHALL NOT let a unit be placed on
a greyed square. It SHALL say, near the board, why part of it is greyed — that
in a two-player game each player deploys on their own half and the middle row,
where there is one, is neutral.

The greying SHALL apply only while placing units during setup. Once setup is
committed, or on the play board of a resolved game, the board SHALL be drawn
without it.

#### Scenario: A restricted seat sees the other half greyed

- **WHEN** a seat in a two-player game is deploying units
- **THEN** the squares of the other half, and any neutral row, are drawn greyed out
- **AND** the seat's own half is drawn normally

#### Scenario: Nothing can be deployed on a greyed square

- **WHEN** a seat chooses a greyed square while deploying
- **THEN** no unit is deployed there

#### Scenario: An unrestricted seat sees no greying

- **WHEN** a seat in a game that is not two-player is deploying units
- **THEN** the whole board is drawn without greying

#### Scenario: The greying is only for placing

- **WHEN** the seat has committed its setup, or is looking at the play board
- **THEN** the board is drawn without any placement greying

### Requirement: The Armoury Lists What Is Deployed And Offers To Take It Back

The system SHALL list, in the armoury, the units this seat has deployed and
not committed, each with the square it stands on, and SHALL offer to take any
of them back. Taking one back SHALL free its square and its points, and the
board SHALL be redrawn without it.

The list SHALL NOT be offered once the seat's setup is committed, where taking
a unit back is refused.

#### Scenario: The deployed units are listed

- **WHEN** a seat has deployed units and not committed them
- **THEN** each is listed with its name, its type and its square

#### Scenario: Taking one back from the armoury

- **WHEN** the player takes a listed unit back
- **THEN** it is gone from the list and from the board
- **AND** the other units are untouched

#### Scenario: A commit refused for a clash can be fixed

- **WHEN** a commit is refused because a unit clashes with a square another player has committed to
- **THEN** the seat stays in the armoury with its units listed
- **AND** taking the clashing unit back and committing again is accepted

### Requirement: A Setup Can Be Cleared In One Action

The system SHALL offer, while a seat's setup is not committed and it has
deployed at least one unit, a single control that takes back every unit that
seat has deployed, freeing all of their squares and all of their points.

Taking an army back one unit at a time is the only way to start again, and a
player who has laid out a dozen units and changed their mind is asked for a
dozen decisions to unmake one. Because it undoes more than a click usually
does, it SHALL be confirmed before anything is taken back, and refusing the
confirmation SHALL leave the setup untouched.

The control SHALL NOT be offered where there is nothing to take back, nor
once the seat's setup is committed, where taking a unit back is refused.

#### Scenario: Clearing a deployed army

- **WHEN** a seat with deployed, uncommitted units uses the control and
  confirms it
- **THEN** none of that seat's units are deployed
- **AND** the board and the deployed list are drawn without them
- **AND** the whole of the seat's budget is available again

#### Scenario: Thinking better of it

- **WHEN** the control is used and the confirmation is refused
- **THEN** every unit is still deployed where it was

#### Scenario: Nothing to clear

- **WHEN** a seat has deployed nothing
- **THEN** no control to clear is offered

#### Scenario: A setup that is already committed

- **WHEN** a seat's setup is committed
- **THEN** no control to clear is offered

#### Scenario: Only this seat's units

- **WHEN** a seat clears its board in a game where other seats have deployed
- **THEN** only that seat's units are taken back

### Requirement: A Statistic Cannot Be Typed Outside Its Range

The system SHALL bound the number fields it offers to the ranges the rules
enforce — a unit type's attack, health and energy, the board's size, and a
seat's number and budget — so that a value the server would refuse cannot be
submitted from the interface. A negative attack was accepted by the field,
sent, and refused only by the server.

#### Scenario: A negative statistic

- **WHEN** a negative value is entered for a unit type's attack, health or energy
- **THEN** the form does not submit it

#### Scenario: The bounds are the rules'

- **WHEN** the design fields are shown
- **THEN** attack accepts 0 to 10, health 1 to 10, and energy 0 to 100

### Requirement: A Board Shows Only What The Seat May See

The system SHALL draw the board during setup from the view published for the
seat being played, and SHALL NOT draw anything that view does not hold. Once
the game is resolved the board SHALL be drawn from the record, which shows
every seat the whole board, as `visibility` grants once a game is finished.

The interface SHALL NOT decide what to conceal. What a seat may see is decided
where `visibility` decides it, and everything the interface is given is
therefore already fit to be shown.

#### Scenario: Drawing the board

- **WHEN** the board is drawn for a seat whose game is not yet resolved
- **THEN** it shows the units that seat's published view holds
- **AND** nothing else stands on any square

#### Scenario: An enemy not in contact

- **WHEN** an enemy unit has not been in contact with this seat's units and the game is not yet resolved
- **THEN** it is not drawn
- **AND** its square is drawn as empty

#### Scenario: Drawing the replay

- **WHEN** the board is drawn for a seat from a resolved game's record
- **THEN** it shows every unit of every player as the record holds them

#### Scenario: The observer's board

- **WHEN** the board is drawn for the observer
- **THEN** it shows every unit of every player, as `visibility` grants it

### Requirement: The Board Is Drawn At The Size Of Its Pane

The system SHALL draw the board at the width of the pane it is in, keeping its
proportions, rather than at a fixed size decided by the number of squares.

The board is what a player reads the game from, and it was the smallest thing
on the screen: a small board in a wide pane left most of that pane empty and
every unit the size of a full stop.

The board SHALL NOT be drawn taller than the window it is in, so that a board
with more rows than columns can still be seen at once, and SHALL NOT be
stretched: a square stays square at every size.

#### Scenario: A board in a wide pane

- **WHEN** the board is drawn in a pane wider than its natural size
- **THEN** it is drawn at the width of that pane
- **AND** each square is still square

#### Scenario: A board taller than the window

- **WHEN** the width of the pane would make the board taller than the window
- **THEN** it is drawn no taller than the window, keeping its proportions

#### Scenario: A narrow screen

- **WHEN** the board is drawn on a screen narrower than its natural size
- **THEN** it is drawn to fit that screen rather than pushing the page sideways

### Requirement: Contact Lost Is Shown As Contact Lost

The system SHALL tell a player when an enemy unit they could see has dropped
out of their view because contact was not repeated, rather than letting it
disappear without explanation.

The interface SHALL NOT draw a unit on a square its view no longer places it
on. A player is not entitled to remember where an enemy was, and an interface
that showed it would give them what the rules withhold.

#### Scenario: An enemy fought last turn and not this one

- **WHEN** an enemy unit that was visible is no longer in this seat's view
- **THEN** the player is told contact with it was lost
- **AND** no unit is drawn where it stood

#### Scenario: Contact kept

- **WHEN** an enemy unit is in this seat's view again this turn
- **THEN** it is drawn where the view places it
- **AND** nothing says contact was lost

#### Scenario: No remembered position

- **WHEN** contact with an enemy unit has been lost
- **THEN** the board shows nothing on the square it was last seen on

### Requirement: Committing Is Final And Is Shown To Be

The system SHALL make a player confirm a commit before it is sent, saying that
it cannot be withdrawn or amended and that the game will be played out from
it. After committing, it SHALL NOT offer to change the setup.

#### Scenario: Confirming a commit

- **WHEN** a commit is asked for
- **THEN** the player is told it cannot be withdrawn or amended, and that the game plays out from it
- **AND** it is sent only once they confirm

#### Scenario: After committing

- **WHEN** a setup has been committed
- **THEN** no type, program, unit or flag can be changed
- **AND** the board can still be seen

#### Scenario: The commit that has just landed

- **WHEN** a commit has been accepted
- **THEN** the interface says so without being reloaded
- **AND** it stops offering to commit

### Requirement: What The Last Turn Did Is Shown

The system SHALL show, for the turn being replayed, how the board changed
and every order of the seat's units that the turn did not carry out, each
naming the unit, its square and the reason.

The board's change SHALL be shown as movement from where the units were to
where they are, so that what happened is visible rather than only its result.

#### Scenario: Units that moved

- **WHEN** a replayed turn moved units
- **THEN** each is shown moving from its old square to its new one

#### Scenario: Orders that were refused

- **WHEN** a replayed turn refused an order of one of the seat's units
- **THEN** it is shown, naming the unit, its square and the reason

#### Scenario: Nothing refused

- **WHEN** a replayed turn refused nothing of the seat's
- **THEN** nothing is shown as refused

#### Scenario: The report describes one turn

- **WHEN** the replay moves to another turn
- **THEN** what is shown describes that turn
- **AND** the previous turn's refusals are not shown with it

### Requirement: A Setup Can Be Changed Until It Is Committed

The system SHALL let the administrator size the board again, and add and
remove seats, for as long as the setup holding them has not been committed,
and SHALL say that this is what it is offering.

#### Scenario: Sizing the board again

- **WHEN** the administrator sizes a board that already has a size, before
  committing
- **THEN** the board becomes that size

#### Scenario: Removing a seat

- **WHEN** the administrator removes a registered seat before committing
- **THEN** it is no longer registered and no longer offered in the lobby

#### Scenario: After committing

- **WHEN** the setup has been committed
- **THEN** neither the size nor the seats are offered for changing
- **AND** the lobby stops offering to set that game up
- **AND** the administrator's setup screen says the setup is committed rather
  than showing forms whose every answer would be refused

#### Scenario: A setup that cannot be committed

- **WHEN** the administrator commits a setup that has no board
- **THEN** the commit is refused, saying the board must be set first
- **AND** the game is left exactly as it was, with its setup still to do

#### Scenario: Several games at once

- **WHEN** one game's setup is committed and another's is not
- **THEN** each says which of the two it is
- **AND** only the one still to be set up is offered a setup screen

### Requirement: Losing The Server Is Said And Recovered From

The system SHALL say, when the server stops answering, that it is not
reaching it and is still trying, and SHALL keep trying rather than stopping
at the first failure.

A screen that has quietly stopped asking looks exactly like a game in which
nothing is happening, so a player waiting for a turn cannot tell the
difference between the others thinking and their own tab having given up.

#### Scenario: The server goes away under an open screen

- **WHEN** a request fails because the server did not answer
- **THEN** the screen says it is not reaching the server and is still trying

#### Scenario: The server comes back

- **WHEN** the server answers again
- **THEN** the screen carries on from where it was, without being reloaded
- **AND** stops saying it is not reaching the server

#### Scenario: A refusal is not a lost connection

- **WHEN** a request is refused because the session is not signed in
- **THEN** the screen asks for a sign-in rather than retrying for ever

### Requirement: A Committed Setup Is Shown As Committed

The system SHALL show a player who has committed a setup what they committed,
where they committed it, and that it takes the field when the first turn
resolves.

Until that turn resolves the army is published orders and stands on no board,
so a screen drawn from the board alone shows a player nothing of theirs and
reads as work lost.

A seat that has committed SHALL be taken to the board rather than to the
armoury, and the armoury SHALL NOT offer to design or deploy for a seat whose
setup is committed. This SHALL hold once the turn has resolved as well as
before it: a seat whose army was published and then destroyed has no setup
left to do, and offering it the forms invites commands that are all refused.

#### Scenario: The board before the first turn

- **WHEN** a player has committed a setup and the first turn has not resolved
- **THEN** the units they committed are shown where they deployed them
- **AND** they are shown as not yet on the board
- **AND** the screen says the first turn is what puts them there

#### Scenario: Coming back from the lobby

- **WHEN** a player who has committed a setup opens their seat from the lobby
- **THEN** they are taken to the board

#### Scenario: The armoury after committing

- **WHEN** a player who has committed a setup reaches the armoury
- **THEN** it says the setup is committed and offers no design or deployment

#### Scenario: The armoury after the setup turn has resolved

- **WHEN** a player whose setup has been resolved reaches the armoury
- **THEN** it says the setup is over and offers no design or deployment
- **AND** it sends them to the board

#### Scenario: Who is being waited for

- **WHEN** a player has committed a setup and another seat has not
- **THEN** the seats still to commit a setup are named

### Requirement: The Forces Are Listed Where They Can Be Compared

The system SHALL list, beside the board, the player's own units with what each
has left and what it was built with, and every enemy type that player has met
with the statistics it was designed with.

A player deciding whether to attack is comparing two designs. Statistics kept
only in a tooltip cannot be compared, and cannot be read at all on a
touchscreen.

The list SHALL be shown to a watching session as well, which has no orders
tray to read statistics from.

#### Scenario: Weighing an attack

- **WHEN** a player has met an enemy type
- **THEN** its attack, health and energy are listed beside their own units'

#### Scenario: A unit that has been lost

- **WHEN** one of the player's units has been destroyed
- **THEN** it is listed and marked as destroyed rather than dropped

#### Scenario: Watching

- **WHEN** a session is watching rather than holding a seat
- **THEN** it can read the statistics of every unit it can see

### Requirement: The Board And The Trays Take Turns Where They Do Not Fit

The system SHALL, where the board and the tabs beside it cannot be shown side
by side, show one of them at a time and offer one control that switches
between them, saying which is being shown.

On a phone the board and the trays are one column, so reading the orders means
scrolling the board away and ordering means scrolling back — with the arrow
that was just drawn off the top of the screen. Where both fit, both are shown:
the control SHALL NOT be offered at a width that has room for the pair, and
SHALL NOT hide anything there.

The choice SHALL survive the screen being redrawn, so that giving an order
does not throw the player back to the other view.

#### Scenario: Two panes that do not fit

- **WHEN** the play screen is used at a width too narrow for the board and
  the trays side by side
- **THEN** one of them is shown, with a control that switches to the other
- **AND** the control says which is being shown

#### Scenario: Switching to the trays and back

- **WHEN** the control is used
- **THEN** the other pane is shown in place of the one that was

#### Scenario: Ordering does not switch the view back

- **WHEN** a unit is ordered while the trays are being shown
- **THEN** the trays are still what is shown

#### Scenario: A screen with room for both

- **WHEN** the play screen is used at a width that fits the board and the
  trays side by side
- **THEN** both are shown, and no switch is offered

#### Scenario: Reached without a pointer

- **WHEN** the switch is used from the keyboard
- **THEN** it switches the view, and says which view it has switched to

### Requirement: A Unit Is Moved By Dragging It

The system SHALL let a unit be moved by dragging it and dropping it on a
square, with a mouse and with a finger, on the board a seat deploys on.

Picking a piece up and putting it down is what a person does to a board, and
the interface offered nothing of the kind: a unit could be placed only by
choosing a square.

- While setting up, dropping a deployed unit on a square that seat may deploy
  in SHALL move it there, and the unit SHALL keep its name, its type and its
  designation as the flag carrier.
- A drop the rules do not allow - a square outside the seat's placement area,
  a square already occupied, or anywhere off the board - SHALL change
  nothing, and SHALL say why, leaving the unit where it was.
- Dragging SHALL NOT be the only way to deploy: choosing a square SHALL keep
  working.
- Dragging SHALL be offered only where deploying is offered: not to a
  watching session, not once the seat has committed, and not in the replay.
- A drag SHALL move a unit only where it began on a square one of the seat's
  own units stands on.

#### Scenario: Dragging a deployed unit to another square

- **WHEN** a player drags one of their deployed units onto an empty square
  they may deploy in, while their setup is not committed
- **THEN** the unit stands on that square
- **AND** it is the same unit, with its name, its type and its flag if it
  carried one

#### Scenario: Dragging a unit somewhere it may not be deployed

- **WHEN** a deployed unit is dropped on a square the seat may not deploy in
  or that something already stands on
- **THEN** the unit is still on the square it was on
- **AND** the player is told why the drop was refused

#### Scenario: Dragging a unit to order it

- **WHEN** a unit is dragged on the replay board
- **THEN** no order is given: orders are the controllers' alone
- **AND** the board is unchanged

#### Scenario: Dropping a unit somewhere it cannot reach

- **WHEN** a deployed unit is dropped off the board during setup
- **THEN** it is still on the square it was on

#### Scenario: Dragging with a finger

- **WHEN** the interface is used on a touchscreen
- **THEN** a unit can be dragged and dropped with a finger
- **AND** the board does not scroll or select text while a unit is being
  dragged

#### Scenario: The keyboard is still there

- **WHEN** a player chooses a square from the keyboard instead
- **THEN** they deploy and take back units exactly as before

#### Scenario: Nothing to drag

- **WHEN** the session is watching, or the seat has committed, or the game is
  resolved
- **THEN** dragging a unit does nothing

#### Scenario: A drag from an empty square is a box, not a move

- **WHEN** a drag begins on a square none of the player's units stands on
- **THEN** no unit is moved
- **AND** no selection box is drawn, there being nothing to select a group for

### Requirement: What The Turn Did Is Told As A Feed

The system SHALL show, for the turn being replayed, an account of what the
turn did in the order it happened - units placed and moved, engagements,
every attack with the damage it dealt, and every unit destroyed - and SHALL
let the turns before it be read, so a player can read back how the position
was arrived at.

The account SHALL be the one the server wrote for that seat. The interface
SHALL NOT decide for itself what may be told.

#### Scenario: A fight the seat was in

- **WHEN** a replayed turn is one in which one of the seat's units fought
- **THEN** the account names who struck whom, for how much, and where
- **AND** says which units were destroyed

#### Scenario: A turn that is over

- **WHEN** the replay is at a later turn
- **THEN** the earlier turns' accounts can still be read

#### Scenario: Nothing the seat could see

- **WHEN** a replayed turn is one in which nothing the seat could see happened
- **THEN** the account says so rather than showing another seat's turn

### Requirement: Where The Fighting Was Is Marked On The Board

The system SHALL mark, on the squares themselves, where the last turn was
fought, what was lost there, and where a unit fell.

A figure marked on a square SHALL be the health units lost there, counting for
each unit no more than the health it had when it was struck.

A coordinate in a list is not a picture of a battle, and the board is what a
player is looking at.

#### Scenario: A square that was fought over

- **WHEN** a turn resolves having fought over a square the seat can see
- **THEN** that square is marked as fought over
- **AND** the health the seat's own units lost there is shown on it, unless only other units fell there

#### Scenario: A unit destroyed

- **WHEN** a unit is destroyed on a square
- **THEN** the square is marked as one where a unit fell

#### Scenario: A unit struck for more than it had

- **WHEN** the seat's unit of 3 health is struck for 10 and for 3 on one square, and no other unit of the seat is struck there
- **THEN** the figure on that square is 3

#### Scenario: Two units struck on one square

- **WHEN** the seat's unit of 2 health is struck for 5 and its unit of 8 health is struck for 5 on the same square
- **THEN** the figure on that square is 7

#### Scenario: A unit struck twice on one square in a turn

- **WHEN** the seat's unit of 5 health is struck for 2, survives, and is struck for 10 in a second exchange marked on the same square
- **THEN** the figure on that square is 5

#### Scenario: Only other units were hurt

- **WHEN** the seat lost no health on a square and the figure shown is for other units
- **THEN** that figure is capped in the same way, for each unit struck

#### Scenario: Units of one name on both sides

- **WHEN** two players' units of the same name strike each other
- **THEN** the health each lost is counted to its own player

#### Scenario: A fought-over square is described

- **WHEN** the square is pointed at or read out
- **THEN** the health lost is given for each side that lost any, the side marked on the square with the same figure

#### Scenario: A fallen unit is named once

- **WHEN** a square is described where a unit fell, and the turn's record repeats its destruction
- **THEN** that unit is named once among those destroyed there

#### Scenario: A turn recorded without the health of the units struck

- **WHEN** a turn recorded before attacks carried that health is replayed
- **THEN** the square is marked with the damage recorded, uncapped

#### Scenario: A quiet turn

- **WHEN** a turn resolves with no fighting the seat can see
- **THEN** no square is marked

### Requirement: A Fallen Unit And The Figure Beside It Are Of One Side

The system SHALL mark a fought-over square for one side, in that side's
colour: the seat's own where a unit of its own fell, or where no unit fell and
it lost health there, and the others' otherwise. The figure on the square and
the mark of a fallen unit SHALL both be about that side.

#### Scenario: Only an enemy fell, and the seat was hurt

- **WHEN** the seat's unit loses 2 health on a square and survives, and destroys an enemy of 5 health there
- **THEN** the square is marked with a fallen unit and the figure 5, both in the colour of the others' loss

#### Scenario: Both sides lost a unit

- **WHEN** a unit of the seat's own and an enemy are both destroyed on a square
- **THEN** the square is marked with a fallen unit and the health the seat's own units lost, both in the colour of the seat's loss

#### Scenario: Nobody fell

- **WHEN** units are hurt on a square, the seat's own among them, and none is destroyed
- **THEN** the figure is the health the seat's own units lost, and no fallen unit is marked

#### Scenario: An enemy fell to blows the seat was not told of

- **WHEN** only another player's unit fell on a square, and the seat was told of no blow on any unit but its own
- **THEN** the square is marked with a fallen unit in the colour of the others' loss, and with no figure

#### Scenario: Somebody watching

- **WHEN** the replay is read by somebody who has no units in the game
- **THEN** the figure is the health every unit lost on the square, in the colour of the others' loss

### Requirement: What A Glyph Means Belongs To The Glyph

The system SHALL explain what it has drawn on the board through the thing it
has drawn — what is said of a unit, a flag, a square or a mark when it is
pointed at or read out — and SHALL NOT explain it in prose beneath the board.

A key under a board is read once and read past for the rest of the game, while
taking the room the board itself should have. What a unit is, that a flag is a
flag, that a square was fought over: each of these was written out below a
board that was already drawing them.

A unit's description SHALL say what it is and whose it is, what it was built
with and what it has left, and SHALL say the two things about it that a player
could not otherwise see: that it is deployed and not yet on the field, and
that the order it is under has been committed.

This SHALL apply to explanation only. Nothing a player compares or acts on
SHALL be moved into a pointer: the statistics stay in the tables that list
them, the flag its carrier holds stays in the roster, what the turn did stays
in the account of the turn, and that a committed setup takes the field with
the first turn is still said in words that need no pointer.

#### Scenario: The board's pane

- **WHEN** the board is drawn
- **THEN** no key, legend or note explaining its glyphs is drawn beneath it

#### Scenario: A unit not yet on the field

- **WHEN** a unit was deployed in a committed setup the first turn has not
  resolved
- **THEN** its description says it is not on the field yet
- **AND** the screen still says in words that the first turn is what puts it
  there

#### Scenario: A committed order

- **WHEN** a unit is under an order that has been committed
- **THEN** its description says the order cannot be changed until the turn
  resolves

#### Scenario: What is still said in words

- **WHEN** a player reads the screen without pointing at anything
- **THEN** the statistics, who carries the flag and what the last turn did are
  all still there to read

### Requirement: A Decided Game Is Shown As Decided

The system SHALL show the outcome of a resolved game, saying who won, that it
was a draw, or that it stopped undecided and why, and SHALL show it at the
replay's final turn.

#### Scenario: A game that is won

- **WHEN** a game is decided with a winner
- **THEN** the outcome names the winner in words a player reads
- **AND** it says whether that winner is this seat

#### Scenario: A draw

- **WHEN** the last players lose their last playable unit together
- **THEN** the outcome is shown as a draw

#### Scenario: An undecided stop

- **WHEN** a game stopped because its state repeated or the cap was reached
- **THEN** the outcome says so, and on which turn

#### Scenario: The final board stays visible

- **WHEN** a game has been resolved
- **THEN** the board as it finished can still be seen

#### Scenario: An eliminated player

- **WHEN** a player was eliminated before the game was decided
- **THEN** the replay tells them they are out when it reaches that turn
- **AND** they may still watch the rest of the record

### Requirement: The Game Can Be Played From The Keyboard

The system SHALL let a player design a type, write its program, deploy units,
designate the flag, commit, and drive the replay - scrub, play, pause, step
and change speed - using the keyboard alone. Every action the interface offers
by pointing SHALL be reachable without pointing.

What has been selected SHALL be visible, and by more than colour alone.

#### Scenario: Playing a turn without a pointer

- **WHEN** a player uses only the keyboard
- **THEN** they can design types, write programs, deploy and take back units, designate the flag and commit
- **AND** they can step through the replay's turns, play and pause, and change the speed

#### Scenario: A group built with a pointer is ordered from the keyboard

- **WHEN** a player presses an arrow key on the replay board
- **THEN** the keyboard cursor moves; no unit is ordered, there being no groups and no orders

#### Scenario: The selection is visible

- **WHEN** a unit or a control is selected
- **THEN** which it is is shown by something other than colour alone

#### Scenario: Moving about the board

- **WHEN** the keyboard is used to move about the board
- **THEN** the square or unit reached is announced by what is shown

### Requirement: The Flag Is Designated In The Armoury

The system SHALL let a player choose which of their deployed units carries
their flag while they are setting up, SHALL show which one currently does, and
SHALL NOT offer the choice once the setup is committed.

Where a player has deployed units and designated none, the interface SHALL say
that a carrier is needed before the setup can be committed, before the commit
is attempted rather than after.

#### Scenario: Choosing a carrier

- **WHEN** a player chooses one of their deployed units during setup
- **THEN** that unit is shown as carrying the flag

#### Scenario: Changing the choice

- **WHEN** a player chooses a different unit before committing
- **THEN** only the second is shown as carrying it

#### Scenario: Committing without one

- **WHEN** a player has deployed units and designated no carrier
- **THEN** the interface says a carrier is needed
- **AND** does not offer to commit the setup

#### Scenario: After committing

- **WHEN** the setup is committed
- **THEN** the carrier is shown and cannot be changed

### Requirement: Every Flag Is Drawn On The Board

The system SHALL draw every flag in the game on the square it stands on,
whoever it belongs to and whether or not its carrier has been met, and SHALL
say in the roster which unit carries the player's own flag.

A flag drawn for a carrier the seat has not met SHALL show the square and the
owner and nothing else: no symbol, no type and no statistics.

#### Scenario: An enemy flag out of contact

- **WHEN** an enemy flag stands on a square the seat cannot otherwise see
- **THEN** the square is drawn with a flag mark naming the player it belongs to
- **AND** no unit, type or statistics are drawn for it

#### Scenario: The seat's own flag

- **WHEN** the seat's own units are listed
- **THEN** the one carrying the flag is marked as the carrier

#### Scenario: A flag that has fallen

- **WHEN** a flag carrier has been destroyed
- **THEN** no flag is drawn on any square for that player

### Requirement: An Eliminated Player Is Told They Are Out

The system SHALL tell a player whose flag has fallen, when the replay reaches
that turn, that they are out of the game and why, and SHALL keep showing them
the board and what the turns do to the end of the record.

#### Scenario: Losing the flag

- **WHEN** the replay reaches the turn that destroys a player's flag carrier
- **THEN** that player is told they are out, and why

#### Scenario: Watching afterwards

- **WHEN** the replay moves past that turn
- **THEN** the board and the account of each turn keep arriving

### Requirement: A Program Is Written In The Armoury

The system SHALL let a player write or paste the program of one of their
types in the armoury during setup, listing each line's tick cost beside it as
the server's check reports it, and what the type's compute buys. A line the
compiler refuses SHALL be marked where it stands with the compiler's message,
and the program SHALL NOT be sent until it is accepted. Compute SHALL be
chosen beside the other three statistics, and a type whose compute is 0
SHALL be offered no program.

#### Scenario: Writing a program

- **WHEN** a player types a program for one of their types
- **THEN** each line shows its tick cost once the check has answered
- **AND** the total ticks of a straight run, the ticks an energy buys and the per-turn cap are shown

#### Scenario: A bad line

- **WHEN** a line reads `hold()` with no semicolon, or uses a name that is not declared
- **THEN** that line is marked with the compiler's message
- **AND** the program is not sent until it is fixed

#### Scenario: A type with no controller

- **WHEN** a type's compute is 0
- **THEN** the armoury offers no program for it, saying it has no controller

### Requirement: The Game Is Watched As A Replay

The system SHALL show a resolved game as a replay: a scrubber over every turn
of the record, controls to play, pause, step forward and back, and a speed
the viewer chooses, the board at each turn drawn from the record with every
unit on it. While any player's setup is uncommitted the interface SHALL say
it is waiting for setups, naming whose, and SHALL move to the replay of its
own accord when the game resolves.

#### Scenario: Scrubbing

- **WHEN** the viewer drags the scrubber to turn 12
- **THEN** the board after turn 12 is drawn, with every unit on it

#### Scenario: Playing at a speed

- **WHEN** the viewer presses play at a chosen speed
- **THEN** turns are shown one after another at that speed, each unit moving from its old square to its new
- **AND** pause stops on the turn being shown

#### Scenario: Stepping

- **WHEN** the viewer steps forward and then back
- **THEN** the next turn is shown, then the one before

#### Scenario: Waiting for setups

- **WHEN** a player has committed and another has not
- **THEN** the interface says it is waiting and whose setups are to come
- **AND** when the last is committed it shows the replay without being reloaded

#### Scenario: Opening a resolved game

- **WHEN** a seat opens a game that has been resolved
- **THEN** the replay opens at its final turn and shows the result

### Requirement: What A Seat's Army Knew Is Shown On Request

The system SHALL let a seat switch the replay's board, at any turn, between
the whole board and the board as that seat's army knew it after that turn:
known-empty squares, friends, remembered enemies with the turn they were met,
flags, and unknown squares drawn as unknown. The observer and the
administrator SHALL be able to choose any seat's knowledge.

#### Scenario: What my army knew

- **WHEN** a seat switches turn 12 to what its army knew
- **THEN** only squares its army had stood on, fought on or seen are drawn as known
- **AND** a remembered enemy is drawn with the turn it was met

#### Scenario: Back to the whole board

- **WHEN** the seat switches back
- **THEN** every unit on the board after turn 12 is drawn

### Requirement: A Seat Reads Its Controllers' Traces

The system SHALL show a seat, for the turn being replayed, what each of its
own units' controllers did: ticks spent, energy charged, the order given,
what was said and to whom, any message dropped, whether it slept or was
woken, and whether it halted and on which line of its source, with the
line's text. It SHALL show no other seat's traces, programs or compute. The
observer and the administrator SHALL see every seat's.

#### Scenario: Reading a trace

- **WHEN** a seat replays a turn
- **THEN** each of its units lists its ticks, energy charged, order, words and any halt for that turn

#### Scenario: A halt is shown where it happened

- **WHEN** a unit's controller halted at the cap or at a fault on that turn
- **THEN** its trace says so, names the source line and shows the statement on it
- **AND** the unit is shown holding

#### Scenario: The other seat's thinking is withheld

- **WHEN** a seat replays a turn
- **THEN** nothing of any other seat's controllers is shown

### Requirement: The Armoury Prices A Line By What It Compiles To

In the armoury's program listing a source line SHALL be priced by the ticks
of the machine words compiled from it, as the server's check reports them,
and the line that opens a function SHALL also show the function's total. A
comment, a blank, a declaration without an initialiser and a directive SHALL
show no cost. A table of what each operation and builtin costs SHALL be
readable from the editor.

#### Scenario: Pricing a function

- **WHEN** a player types `void rest(void) { sleep(1); }` on one line and `rest();` on another
- **THEN** the first line shows the function's total of 3 ticks and the second shows 1

#### Scenario: A declaration costs nothing

- **WHEN** a player types `int count;`
- **THEN** the line shows no cost

#### Scenario: Reading the cost table

- **WHEN** a player asks to see what things cost from the program editor
- **THEN** every operation and builtin is listed with its ticks, and the ticks a point of compute buys is stated

### Requirement: The Machine Code Is Folded Beneath The Listing

The armoury SHALL offer the compiled machine code of the program being
edited, folded shut beneath the listing until the player opens it, with each
source line as a comment above the words it became, and SHALL show nothing of
it while it is folded.

#### Scenario: Opening the machine code

- **WHEN** a player opens the machine-code panel
- **THEN** they read the Forth the server compiled, with their own lines as comments above it

#### Scenario: Folded until asked

- **WHEN** a player writes a program and reads its listing
- **THEN** no Forth word is on the screen until the panel is opened

#### Scenario: It follows the text

- **WHEN** a player edits a line and the server's check answers
- **THEN** the open panel shows the machine code of the edited program

### Requirement: The Interface Has One Dark Scheme

The system SHALL draw every screen in one dark arcade scheme, whatever scheme
the browser asks for. Text SHALL have a contrast of at least 4.5 to 1 with
what is behind it, and sprites, blocks and icons at least 3 to 1.

#### Scenario: A browser set to light

- **WHEN** the interface is opened in a browser that prefers a light scheme
- **THEN** it is drawn in the dark one

#### Scenario: Contrast

- **WHEN** the colours used for text, players and statistics are measured against the backgrounds they are drawn on
- **THEN** each meets the contrast stated

### Requirement: Headings Are Pixel-Drawn And Everything Else Is Plain

The system SHALL draw screen headings in a pixel style, and SHALL keep
programs, tables, forms and sentences in a plain readable face. A heading
SHALL still be read out, and found by its text, as a heading.

#### Scenario: A heading read out

- **WHEN** a screen reader reaches a heading
- **THEN** it reads the heading's words once, as a heading

#### Scenario: A heading on a narrow screen

- **WHEN** a heading is wider than the screen
- **THEN** it wraps between words rather than pushing the page sideways

### Requirement: A Unit Is Drawn As Its Sprite

The system SHALL draw every unit as its sprite, in the sprite's own colours
and the right way up, on the board, in the armoury and in the forces list. A mark that
is not a sighting of a unit - a flag whose carrier is unmet, an enemy an army
only remembers - SHALL NOT be drawn as a sprite.

#### Scenario: Two types on the board

- **WHEN** a Runner and a Keep are on the board
- **THEN** each is drawn with its own type's sprite rather than a letter

#### Scenario: A remembered enemy

- **WHEN** the replay shows what an army knew and that army remembers an enemy
- **THEN** the memory is drawn as a mark with its turn and not as a sprite

#### Scenario: A unit read out

- **WHEN** a unit is pointed at or read out
- **THEN** its name, type, owner and statistics are given in words

### Requirement: A Frame Says Whose A Unit Is

The system SHALL frame each unit's square in its player's colour, the seat's
own in an unbroken line and an enemy's in a broken one, and SHALL use a
player's colour for nothing but ownership. In a game of three or more players,
and to a watching session, each unit SHALL also carry its player's number. To
a watching session every frame SHALL be unbroken.

#### Scenario: Two players

- **WHEN** a seat's board in a two-player game is drawn
- **THEN** its own units have unbroken frames in one colour and the enemy's have broken frames in another

#### Scenario: Without colour

- **WHEN** a seat's board is seen with no colour at all
- **THEN** its own units can still be told from the enemy's

#### Scenario: Three players

- **WHEN** a board holding three players' units is drawn
- **THEN** each unit shows the number of the player it belongs to

#### Scenario: Watching

- **WHEN** the observer watches a game
- **THEN** each unit shows the number of the player it belongs to

### Requirement: Each Unit Is Drawn Apart And Numbered

The system SHALL draw everything belonging to a unit within its own square,
touching no neighbour, and SHALL show the unit's number among its type's units
where the session is given it. Units of a type SHALL be numbered from 1 in
name order, destroyed ones included, so that after the setup is committed a
unit's number never changes.

#### Scenario: Neighbouring units

- **WHEN** units stand on squares beside one another
- **THEN** there is a visible gap between what is drawn for each

#### Scenario: Two of a type

- **WHEN** a player has `runner1` and `runner2` on the board
- **THEN** one is numbered 1 and the other 2

#### Scenario: One of them destroyed

- **WHEN** `runner1` is destroyed
- **THEN** `runner2` is still numbered 2 on every later turn

### Requirement: Every Point Is Its Own Block

The system SHALL draw a statistic as separate blocks with a visible gap
between each, one block to a point, and never as a continuous bar. A value of
ten or more in energy SHALL be drawn as tens and ones, a ten's block differing
from a one's in shape. Zero SHALL be drawn as a mark that is not a block.

#### Scenario: A small value

- **WHEN** a statistic of 4 is drawn
- **THEN** four separate blocks are drawn

#### Scenario: Energy in tens and ones

- **WHEN** an energy of 34 is drawn
- **THEN** three blocks worth ten and four worth one are drawn

#### Scenario: Nothing left

- **WHEN** a unit's energy is 0
- **THEN** no block is drawn and a mark shows that it is nothing rather than unknown

#### Scenario: The widest board on a phone

- **WHEN** a board sixteen squares wide is drawn on a screen 360 pixels wide
- **THEN** each unit's sprite and whose it is can be told apart, and choosing the unit shows its health and energy as figures

### Requirement: Each Statistic Has Its Own Icon, Colour And Row

Attack, health, energy and compute SHALL each have an icon and a colour, the
same on every screen, and SHALL each be drawn in a row apart from the others.
Where there is no room for icons, as on the board, health SHALL always be
above energy. Each icon SHALL have its statistic's name in words for a reader
and on a touchscreen.

#### Scenario: Reading a design

- **WHEN** a type is listed in the armoury
- **THEN** each of its four statistics has its own icon and row of blocks, with its figure beside it

#### Scenario: On a touchscreen

- **WHEN** the armoury or the forces list is used with no pointer
- **THEN** what each icon stands for can be read

#### Scenario: An enemy's compute

- **WHEN** an enemy unit or design is listed for a seat
- **THEN** its attack, health and energy are drawn and nothing is said of its compute

### Requirement: Every Unit's Energy Is Shown On The Board

The system SHALL draw, on the board, the energy each unit has left as blocks,
for an enemy's unit the seat can see as well as for its own. What the unit was
designed with SHALL be given in words in its description and in the forces
list.

#### Scenario: A unit that has spent energy

- **WHEN** a unit designed with 10 energy has 7 left
- **THEN** seven blocks are drawn for its energy
- **AND** its description says 7 of 10

#### Scenario: A unit whose energy is not known

- **WHEN** a unit's energy is not known to the session
- **THEN** neither blocks nor the mark for nothing are drawn for it

### Requirement: The Budget Is Drawn In Blocks

The system SHALL draw the point budget as separate blocks, each worth a whole
number of points that is stated beside them, with the exact points spent, left
and in all given as figures. A block SHALL be lit only if all its points are
left.

#### Scenario: Part of a block left

- **WHEN** a player has 12 points left of 320 and a block is worth 10
- **THEN** one block is lit
- **AND** the figures say 12 left of 320 and that a block is worth 10

### Requirement: A Sprite Is Chosen In The Armoury

The system SHALL let a player pick a type's sprite from pictures of the whole
set while designing it, by pointer or keyboard, showing which is picked by
more than colour. Choosing none SHALL be allowed. The choice SHALL survive a
redraw like the rest of a half-made design.

#### Scenario: Picking a sprite

- **WHEN** a player picks a sprite and defines the type
- **THEN** the type is listed with that sprite and its units are drawn with it

#### Scenario: Picking from the keyboard

- **WHEN** a player reaches the sprites with the keyboard
- **THEN** they can move among them, hear each one's name and pick one

#### Scenario: A refused definition

- **WHEN** a type's definition is refused
- **THEN** the sprite that was picked is still picked

### Requirement: Sprites Shuffle As The Turns Pass

Each sprite SHALL have two frames, and the replay SHALL show one on even turns
and the other on odd ones, so that a turn always looks the same however it was
reached. Nothing SHALL animate while the turn being shown does not change. A
reader who asks for reduced motion SHALL be shown the first frame throughout.

#### Scenario: Stepping forward

- **WHEN** the replay moves from turn 4 to turn 5
- **THEN** every sprite is drawn in its other frame

#### Scenario: Paused

- **WHEN** the replay is paused
- **THEN** no sprite moves

#### Scenario: Reduced motion

- **WHEN** the reader's system asks for reduced motion
- **THEN** every turn is drawn with the first frame

### Requirement: Every Unit's Health Is Drawn Point By Point

The system SHALL draw, for every unit it draws on the board and in the forces
list, one block for each point of health the unit was built with, lit for a
point it still has and empty for one it has lost. Lit and empty SHALL differ
in shape and not only in colour. This SHALL hold for an enemy's unit as for
the seat's own. The figures SHALL be given in the unit's description and in
the forces list.

#### Scenario: A unit that has been fought

- **WHEN** a unit has lost health
- **THEN** what it has left and what it was built with are both shown
- **AND** it is drawn differently from a unit at full health

#### Scenario: On a device with no pointer

- **WHEN** the interface is used on a touchscreen
- **THEN** health is readable without hovering anything

#### Scenario: Health read by counting

- **WHEN** a unit built with 10 health has 7 left
- **THEN** seven lit blocks and three empty ones are drawn

#### Scenario: An enemy nearly finished

- **WHEN** an enemy unit this seat can see has 1 health left of 4
- **THEN** one lit block and three empty ones are drawn
- **AND** the unit is still shown to be an enemy

#### Scenario: A watched board

- **WHEN** a watching session is drawing units coloured by player number
- **THEN** health is drawn in blocks as it is for a seat
- **AND** which player a unit belongs to is still said by its frame's colour and its player's number

### Requirement: The Lobby Offers The Campaign

The lobby SHALL offer the campaign to every account that may hold a seat,
beside the games and not in place of them, saying which chapter and level the
account has got to. It SHALL NOT offer it to the observer. The campaign SHALL
have an address of its own, so that it can be returned to directly.

#### Scenario: A player's lobby

- **WHEN** a registered account opens the lobby
- **THEN** the campaign is offered with the chapter and level the account has reached, and the games are listed as before

#### Scenario: The observer's lobby

- **WHEN** the observer opens the lobby
- **THEN** no campaign is offered

#### Scenario: Returning by address

- **WHEN** the campaign's address is opened again
- **THEN** the campaign is shown as it was left

### Requirement: The C And The Machine Code Are Folded Beneath The Rules

Beneath a rule program the interface SHALL offer the C the rules became and
the machine code that C compiled to, each folded shut until the account
opens it, and SHALL show nothing of either while it is folded. Neither SHALL
be editable there.

#### Scenario: Opening the C

- **WHEN** an account opens the C beneath a rule program
- **THEN** it reads the C program, each rule's words a comment beside the lines it became

#### Scenario: Folded until asked

- **WHEN** an account builds a rule program and reads its costs
- **THEN** no C and no machine word is on the screen

### Requirement: A Step's Formation Is Filled In And Can Be Changed

For an open step the interface SHALL show the formation on the board as the
campaign filled it in, with the points it costs against the step's budget
and the types it uses against those the step allows. The account SHALL be
able to place, move and take back units and choose the flag carrier, by
dragging and by choosing a square. The squares it may not place on SHALL be
greyed out.

#### Scenario: A formation ready to fight

- **WHEN** an account opens a step it has not arranged
- **THEN** the board shows a formation already filled in from its types, and what it costs against the budget

#### Scenario: Rearranging

- **WHEN** an account drags a unit of the formation to another square of its half
- **THEN** the unit stands there, and it is the same unit

#### Scenario: Over the step's limits

- **WHEN** a formation costs more than the step's budget or uses more types than it allows
- **THEN** the interface says which and by how much, and does not offer to fight

### Requirement: The Replay Shows What A Program Did

Where a unit's trace is shown for a turn, the replay SHALL show the unit's
program with what ran on that turn marked. In a campaign fight it SHALL show
the rule list, each rule reading not reached, passed over, tried and passed
on, acted on or halted here. In a multiplayer game, and on a level of Hacker, it
SHALL show the program's listing with the lines that ran marked. A mark SHALL be told by
more than colour.

#### Scenario: Why a campaign unit did what it did

- **WHEN** an account chooses one of its units on a turn of a kept fight
- **THEN** it reads the unit's rules, each saying what the turn did with it, beside the ticks and the order the trace already shows

#### Scenario: Choosing an opposing unit

- **WHEN** an account chooses an opposing unit on a turn of a kept fight
- **THEN** it reads the unit's type, attack, health, energy and square, and is told its program and how it thinks are not shown

#### Scenario: A C program in a multiplayer game

- **WHEN** a seat chooses one of its units on a turn of a resolved game
- **THEN** it reads the type's listing with the lines that ran on that turn marked

#### Scenario: A halt is shown where it happened

- **WHEN** a campaign unit's controller halted on the turn
- **THEN** the rule it halted in reads halted here

#### Scenario: Another seat's program

- **WHEN** a seat chooses a unit that is not its own
- **THEN** no program is shown, as no trace is

#### Scenario: A game recorded before lines were kept

- **WHEN** a seat chooses one of its units in a game resolved before lines were recorded
- **THEN** the listing is shown unmarked, saying the game was recorded before lines were kept

#### Scenario: Code on a level of Hacker

- **WHEN** an account chooses one of its units on a turn of a kept Hacker fight
- **THEN** it reads the C the unit ran, as it was written, with the lines that ran on that turn marked

### Requirement: The Campaign Can Be Played From The Keyboard

Everything the campaign offers by pointing SHALL be reachable from the
keyboard alone: choosing a level, adding a type and setting its statistics,
building and reordering its cards, arranging a formation, reading an enemy,
fighting, skipping, and studying a fight. The keyboard SHALL stay where it was
when a change redraws the screen, and SHALL be on the first thing offered when
a fight has been shown. It SHALL NOT come to anything on a side or a page that
is not shown.

#### Scenario: A step from the keyboard

- **WHEN** a player uses only the keyboard
- **THEN** they can add a type, set its statistics, build its cards, change their order, place its units, choose the flag carrier, fight the level and step through the fight afterwards

#### Scenario: Going round again

- **WHEN** a fight ends while the player uses only the keyboard
- **THEN** one press tries again or goes on, without moving to it first

#### Scenario: Flipping and turning from the keyboard

- **WHEN** a player in a narrow window flips the screen or turns a page from the keyboard
- **THEN** the keyboard stays on the button that was pressed, and a reader is told what is now shown

#### Scenario: A card moved past the end of its page

- **WHEN** a player moves the last card of a page down from the keyboard
- **THEN** the next page is shown with the card on it, and the keyboard is still on that card

### Requirement: A Player Arrives In The Campaign

A player who signs in, or opens the interface at no particular address, SHALL
arrive where a save is chosen, and from there at the furthest level of Basics,
Workshop or Command open in the save they choose, or at the map
once the last of Command is won in it. The observer and
the administrator SHALL arrive in the lobby. An address that names a screen
SHALL open that screen. Where multiplayer is offered the campaign SHALL offer the
way to the lobby and the lobby the way to the campaign.

#### Scenario: A new player

- **WHEN** a player signs in for the first time and chooses a save
- **THEN** the first level of Basics is shown

#### Scenario: A returning player

- **WHEN** a player who has won three levels of Workshop in a save chooses it
- **THEN** the fourth is shown, whatever they have won of Basics

#### Scenario: A player who has won them all

- **WHEN** a player who has won the last level of Command in a save chooses it
- **THEN** the map is shown, at Freeplay

#### Scenario: The administrator and the observer

- **WHEN** either signs in
- **THEN** the lobby is shown

#### Scenario: An address that names a game

- **WHEN** a player signs in at the address of a seat they hold
- **THEN** that seat is shown and not the campaign

#### Scenario: Going to the lobby

- **WHEN** a player chooses multiplayer from the campaign
- **THEN** the lobby is shown and stays shown when the page is reloaded

#### Scenario: A player who had finished before Command

- **WHEN** a player chooses a save in which the last level of Workshop was won before there was Command
- **THEN** the first level of Command is shown

### Requirement: The Campaign Is A Map Of Levels

The interface SHALL call a step of the campaign a level, and SHALL show the
levels of each chapter in order on one map, each with its number, its name and the stars it
has, or a lock where it is not open. A locked level SHALL say which level opens
it and offer nothing to do. A level SHALL be drawn with as many stars as it has
targets, and a level of Freeplay with none. Where the map does not fit the window a button at
the bottom SHALL turn to the rest of it.

#### Scenario: Reading the map

- **WHEN** a player who has won two levels of a chapter opens the map
- **THEN** two levels show their stars, the third is offered to be played and the rest are locked

#### Scenario: A locked level by its address

- **WHEN** the address of a level that is not open is opened
- **THEN** the interface says which level must be won first and offers no fight

#### Scenario: Stars are told by more than colour

- **WHEN** a level has two of its three stars
- **THEN** the two are drawn whole and the third in outline, and a reader is told two of three

#### Scenario: A map of more than one page

- **WHEN** a player whose furthest level is on the map's second page opens the map
- **THEN** the second page is shown, and a button at the bottom turns to the other

### Requirement: A Level Is Played On One Screen

An open level SHALL be one screen holding the board, a workshop for the
player's types, and the button that starts the fight. In a window at least 900
wide all three SHALL be in view together. In a narrower one the button SHALL
always be in view, with the board or the workshop. The board SHALL keep its
place and size while the level is prepared, fought and studied.

#### Scenario: On a desktop

- **WHEN** a level with five types is opened in a window of 1280 by 800
- **THEN** the whole board, the chosen type's statistics and the fight button are visible without scrolling

#### Scenario: On a phone

- **WHEN** the last of a type's rules is reached in a window of 360 by 740
- **THEN** the fight button is still visible, and one press shows the whole board

#### Scenario: The board does not move

- **WHEN** a fight is started, ends and is studied
- **THEN** the board is where it was, and as large, throughout

### Requirement: Nothing In The Campaign Scrolls

In a window at least 360 wide and 640 high, or at least 900 wide and 480
high, a level and the map of levels SHALL each fit the window, and neither the
page nor any part of it SHALL scroll in either direction, whatever is open and
however many types, cards or levels there are, save that the text of a program
and its costs SHALL scroll up and down together within the editor. In a smaller window, or where
enlarged text does not fit, the page SHALL scroll as a whole and nothing SHALL
be cut off.

#### Scenario: A full army on a phone

- **WHEN** a level with eight types, the chosen one with sixteen cards, is opened in a window of 360 by 640
- **THEN** nothing on the screen scrolls, and every type, statistic and card can be reached with buttons

#### Scenario: A low laptop window

- **WHEN** a level is opened in a window of 1366 by 600
- **THEN** nothing on the screen scrolls

#### Scenario: Something is opened on a desktop

- **WHEN** the hint, a card, or the C of a type is opened in a window of 1280 by 720
- **THEN** nothing on the screen scrolls

#### Scenario: Long lines

- **WHEN** a line of the C or of the machine code is wider than the workshop
- **THEN** it is carried on to the next line, and nothing scrolls sideways

#### Scenario: A window too small

- **WHEN** a level is opened in a window of 640 by 360
- **THEN** the page scrolls as a whole, and everything on it can be reached

#### Scenario: A long program on a level of Hacker

- **WHEN** a program of 200 lines is edited in a window of 1280 by 720 or of 360 by 640
- **THEN** its text scrolls within the editor with each line's cost beside it, and the page, the board and the fight button do not move

### Requirement: A Narrow Level Has Two Sides

In a window less than 900 wide a level SHALL show either the board or the
workshop, and a button at the bottom of the screen SHALL flip it from one to
the other and say which it leads to. The button and the one that starts the
fight SHALL be in the same place on both sides. In a wider window both SHALL be
shown and no such button.

#### Scenario: Flipping

- **WHEN** a player on the board's side presses the button at the bottom
- **THEN** the workshop fills the screen in the board's place, and the same button now leads to the board

#### Scenario: Everything is as it was left

- **WHEN** a player opens the second page of a type's cards, flips to the board and flips back
- **THEN** the same page of the same type is shown

#### Scenario: Fighting from either side

- **WHEN** a player on the workshop's side reads the button that starts the fight
- **THEN** it is where it was on the board's side, and where the formation cannot be fought the reason is on the screen

#### Scenario: The window is widened

- **WHEN** a window showing the workshop's side is widened to 1280
- **THEN** the board and the workshop are both shown, with the same type

### Requirement: A Press Flips To What It Asks For

In a narrow window the screen SHALL flip by itself where what was pressed is
answered on the other side, and SHALL NOT flip otherwise.

#### Scenario: Reading an enemy

- **WHEN** a player presses an opposing unit on the board
- **THEN** the workshop's side is shown with what may be read of it

#### Scenario: Moving a unit

- **WHEN** a player picks up one of their own units
- **THEN** the board stays, so that a square can be chosen

#### Scenario: Starting a fight

- **WHEN** a player on the workshop's side starts the fight
- **THEN** the board is shown and the fight plays on it

#### Scenario: Trying again

- **WHEN** a fight that was started from the workshop's side has been shown and the player tries again
- **THEN** the workshop's side is shown, with the type and page it was left at

#### Scenario: Studying a unit

- **WHEN** a player studying a fight presses one of their units
- **THEN** its cards and what the turn did with them are shown, and the turn can be stepped from there

### Requirement: What Does Not Fit Is On Another Page

Where the workshop holds more than its space shows, the rest SHALL be on
further pages, and a button at its bottom SHALL turn to the next and from the
last to the first, saying which page of how many is shown. There SHALL be no
such button where there is one page. A page SHALL hold as much as fits,
except before one that kept its first row as its room grew less. Nothing SHALL be
divided between two.

#### Scenario: More cards than fit

- **WHEN** a type with sixteen cards is shown on a phone
- **THEN** its statistics and first cards are on the first page, and the rest follow in order on the next

#### Scenario: One page

- **WHEN** everything of a type fits
- **THEN** no button for turning a page is shown

#### Scenario: The page follows what was done

- **WHEN** a player adds a card and it is on a further page
- **THEN** that page is the one shown once the card has been made

#### Scenario: The window changes

- **WHEN** the window is made higher or lower
- **THEN** the pages are divided again and the thing that was being worked on is still in sight

#### Scenario: Less room under the rows

- **WHEN** something comes to stand under the rows of a page and leaves them less room
- **THEN** the page begins with the row it began with, where it was, and what no longer fits is on the next

### Requirement: What Is Opened Takes The Workshop's Place

The hint, a level's new icons, a card being changed, a type's looks, the
choice of a sprite, the stock doctrines, the C and the machine code SHALL each
fill the workshop while open, one at a time, with a button that closes it.
Closing it SHALL show the workshop as it was. On a card being changed that button
SHALL say that the player is done, as each change is already kept, and SHALL have the
icon of something confirmed and not that of something closed.

#### Scenario: Changing a card

- **WHEN** a player presses a card
- **THEN** the workshop shows that card, its sentence, the icons to choose from and what can be done with it, and no other card

#### Scenario: Going back

- **WHEN** the player closes it
- **THEN** the page that card is on is shown again

#### Scenario: The hint on a phone

- **WHEN** a player on the board's side asks for the hint and then puts it away
- **THEN** the hint fills the workshop's side, and the board's side is shown again afterwards

#### Scenario: Done with a card

- **WHEN** a player opens a card, changes its number and looks at the button that leaves it
- **THEN** it says "DONE" with a tick, and pressing it shows the list with the card as it was changed

#### Scenario: What is only read

- **WHEN** a player opens the hint or the C
- **THEN** the button that puts it away says "CLOSE"

### Requirement: The Board's Side Can Be Played From

In a narrow window the board's side SHALL show the army's types to choose
which is placed, and SHALL offer the hint, a kept fight to study, and the
formation to be reset. All of it SHALL fit beneath the board.

#### Scenario: Placing another type

- **WHEN** a player chooses a type beneath the board and presses an empty square of their half
- **THEN** a unit of that type is placed there without leaving the board

### Requirement: The Campaign's Old Addresses Still Lead Somewhere

An address of the campaign's earlier screens SHALL open what took their
place: a step's and a kept fight's SHALL open that level, and the army's the
level the player would arrive at.

#### Scenario: A kept fight's old address

- **WHEN** the earlier address of the latest fight of step three is opened
- **THEN** level three is shown

#### Scenario: The army's old address

- **WHEN** the earlier address of the army is opened
- **THEN** the furthest level open to the player is shown

### Requirement: A Level Says Only What It Asks

An open level SHALL show the one line saying what it asks and the points it
gives. The longer statement of what it teaches and its targets SHALL be
shown when the player asks for a hint, and not before. The first time a level
is opened it SHALL show the icons it unlocks, each with its words, until the
player puts them away.

#### Scenario: Opening a level

- **WHEN** a player opens a level
- **THEN** its one line is shown and its longer lesson is not

#### Scenario: Asking for the hint

- **WHEN** the player asks for the hint
- **THEN** the lesson and the targets it has, for points, turns and thinking, are shown, and can be put away

#### Scenario: New icons

- **WHEN** a player opens for the first time a level that unlocks three entries
- **THEN** three icons are shown with the words of each
- **AND** they are not shown again the next time the level is opened in that browser

### Requirement: The Opponent Is Read Off The Board

An open level of an ordinary save SHALL draw the opponent's units where they will stand, with
their flag, and no table of them. Choosing one SHALL show its type's name,
sprite, attack, health and energy in the workshop's place, as blocks with
their figures, and SHALL say that how it thinks is not shown. In a hardcore save the opponent's half SHALL be drawn as
unknown, told apart from an empty square by more than colour, with their flag on its square. An opposing unit shown
while a hardcore fight is studied SHALL be able to be chosen in the same way.

#### Scenario: Choosing an enemy

- **WHEN** a player chooses an opposing unit
- **THEN** its attack, health and energy are shown as blocks and figures, and no compute and no rule

#### Scenario: Going back to work

- **WHEN** the player then chooses one of their own units
- **THEN** the workshop shows that unit's type

#### Scenario: A hardcore save

- **WHEN** a player opens a level of a hardcore save
- **THEN** every square of the opponent's half is drawn as unknown but the one with their flag, and a reader is told so

### Requirement: The Workshop Shows One Type At A Time

The workshop SHALL show one type of the army: its sprite, name, statistics and
rules, with the sprite of each to change between them. Choosing one of the
player's units on the board SHALL show its type. A type SHALL be able to be
renamed, given another sprite or symbol, and removed, the removal only once
confirmed.

#### Scenario: Changing between types

- **WHEN** a player with two types chooses the other's sprite
- **THEN** the workshop shows the other's statistics and rules

#### Scenario: Removing a type is confirmed

- **WHEN** a player asks to remove a type that this level and others use
- **THEN** they are told its units will leave this level and which levels keep it, and it is removed only once they confirm

### Requirement: A Type Begins With A Sprite

Where the army has room the workshop SHALL offer to add a type, by choosing a
sprite and nothing else. The type SHALL then be in the army with a name, a
symbol and lawful statistics, and with no rules. Where the army is full it
SHALL say which level makes room and offer no type to add.

#### Scenario: The first type

- **WHEN** a player whose army is empty opens the first level
- **THEN** the workshop offers the sprites, and choosing one shows the new type with a unit of it on the board

#### Scenario: A full army

- **WHEN** the army holds as many types as it may
- **THEN** the interface says which level makes room for another, and offers none to add

### Requirement: A Statistic Is Set By Its Blocks

Each statistic of the type shown SHALL be drawn as its blocks and its figure,
and SHALL be raised and lowered by a press, with attack, health and compute
also set by pressing the block wanted. What cannot be raised or lowered
further SHALL say so before it is tried. The budget SHALL be drawn as blocks
beside them, and SHALL follow every change.

#### Scenario: Raising a statistic

- **WHEN** a player presses to raise health from 4
- **THEN** five blocks are lit, the figure reads 5, and the budget is less by a point for each unit of the type deployed

#### Scenario: Pressing a block

- **WHEN** a player presses the seventh block of a type's attack of 3
- **THEN** its attack is 7

#### Scenario: A change the rules refuse

- **WHEN** a change would make a design no setup accepts, such as an attack with no energy
- **THEN** the statistic stays as it was and the interface says why

#### Scenario: Compute with rules to run

- **WHEN** a player lowers the compute of a type that has rules to its last point
- **THEN** it goes no lower, and the interface says the rules must be taken out first

### Requirement: What Is Changed Is Kept At Once

Every change made on a level's screen SHALL be kept as it is made, with
nothing to press to save it. The fight SHALL be fought with what the screen
shows: a fight asked for while a change is still being kept SHALL wait for it.
Where a change cannot be kept the interface SHALL say so and SHALL show what is
kept.

#### Scenario: Fighting straight after a change

- **WHEN** a player raises a statistic and starts the fight at once
- **THEN** the fight is fought with the raised statistic

#### Scenario: Leaving without saving

- **WHEN** a player changes a rule, leaves the level and returns
- **THEN** the rule is as they changed it

#### Scenario: The server cannot be reached

- **WHEN** a change is made and the server does not answer
- **THEN** the interface says the change is not kept, and no fight is started without it

### Requirement: A Rule Is A Card Of Icons

A rule SHALL be drawn as a card holding the icon of its condition and the icon
of its action, with the number, signal, squad, order or place either has. Cards SHALL be added,
changed, taken out and put in order. Each part SHALL be chosen from a tray of
the icons the campaign has unlocked and no others. Nothing SHALL be typed as
code.

#### Scenario: Adding a card

- **WHEN** a player adds a card and chooses the icon for low energy and the icon for sleep
- **THEN** the card shows both, with a number for each that asks for one

#### Scenario: Only what is unlocked is offered

- **WHEN** a player opens the tray on the first level
- **THEN** it holds two conditions and two actions

#### Scenario: Putting cards in order

- **WHEN** a player drags the third card above the first, or moves it there from the keyboard
- **THEN** it is first, and is tried first in the next fight

#### Scenario: Moving a card to another page

- **WHEN** a player holds a dragged card over the button that turns the page
- **THEN** the page turns with the card still held, and it can be let go among the cards there

#### Scenario: Starting from a doctrine

- **WHEN** a player starts a type's cards from a stock doctrine that is unlocked
- **THEN** the cards are that doctrine's, and may be changed

#### Scenario: Giving an order

- **WHEN** a player adds an order, chooses the Lance's sprite, chooses `go to a square` and presses a square of the board
- **THEN** the card shows the Lance, the order and the square, and reads in words "order the Lances to go to" that square

#### Scenario: A squad that is not here

- **WHEN** a card names a type with no unit in this level's formation
- **THEN** the card says so by more than colour, and the level can still be fought

### Requirement: Every Icon Can Be Read In Words

Every icon SHALL be told apart from every other without colour, and no icon
SHALL be the only way to know what a rule is. The card under the pointer or
the keyboard SHALL be said as a sentence, in the words `rule-programs` gives
it, and a reader SHALL be told every card as its sentence. An icon in the tray
SHALL show its words.

#### Scenario: Reading a card

- **WHEN** a player points at a card or moves the keyboard to it
- **THEN** its sentence is shown, such as "when my energy is below a step and a strike, sleep 1 turn"

#### Scenario: By a screen reader

- **WHEN** a reader reaches a card
- **THEN** it reads the rule's place in the order and its sentence

### Requirement: A Forced Move Is Its Move With A Push

A move that goes even onto a unit's own SHALL be drawn as the icon of the move
it is the twin of, with a push mark that says so in a word. Where the twin is
unlocked the mark SHALL be turned on and off on the card, and where it is not
it SHALL not be offered.

#### Scenario: Turning the push on

- **WHEN** a player turns the push on for a card whose action is forward
- **THEN** the card shows the same icon with the mark, and its sentence says "even onto my own"

#### Scenario: Before it is unlocked

- **WHEN** a player on the first level looks at a card whose action is forward
- **THEN** no push is offered

### Requirement: A Type's Thinking Is Shown On One Meter

For a type with rules the workshop SHALL show one meter of the most its rules
can use of what its compute buys in a turn, and SHALL say in words whether it
fits. Where it does not it SHALL say what compute would carry it. What each
rule's test and action cost SHALL be shown when asked for, as the server
reports them.

#### Scenario: Rules that fit

- **WHEN** the most a type's rules can use is less than its compute buys
- **THEN** the meter is part filled and the interface says the thinking fits

#### Scenario: Too little compute

- **WHEN** a player lowers compute until the rules can use more than it buys
- **THEN** the interface says the unit can halt and what compute would carry the rules

#### Scenario: Asking for the costs

- **WHEN** a player asks for the costs
- **THEN** each card shows the ticks its test and its action cost

### Requirement: A Fight Plays At Once At One Pace

Starting a fight SHALL show it on the level's own board from its first turn,
with nothing more to press, at one pace of two turns a second but while an
attack is explained. While it is
shown for the first time nothing else SHALL be offered but to skip to its end and,
in the level's heading, to open settings, and
nothing of the army SHALL be able to be changed. A reader who asks for reduced
motion SHALL be shown the same turns at the same pace with units placed and
not slid.

#### Scenario: Starting a fight

- **WHEN** a player starts a fight
- **THEN** its first turn is shown on the same board and each next turn follows half a second later

#### Scenario: Skipping

- **WHEN** the player skips
- **THEN** the last turn worth showing is shown at once, with the result

#### Scenario: A slow connection

- **WHEN** the next turn has not arrived when it is due
- **THEN** the turn being shown stays until it does, and no turn is left out

#### Scenario: A formation that cannot be fought

- **WHEN** a formation breaks one of its level's limits or has no flag carrier
- **THEN** the interface says which and how to mend it, and starts no fight

#### Scenario: The sound during a fight

- **WHEN** a player presses `M` while a fight is shown for the first time
- **THEN** the sound stops and the fight goes on at its pace

#### Scenario: Settings during a fight

- **WHEN** a player opens settings on turn 5 of a fight and closes it again
- **THEN** turn 6 is the next shown, on the beat, and every turn after it at the same pace

#### Scenario: Explaining the first attack

- **WHEN** the explanation of the first attack is done with
- **THEN** the turn after it is the next shown, on the beat, and every turn after that at the same pace

### Requirement: A Result Is Not Told Before It Is Seen

Until the last turn worth showing has been shown, the interface SHALL tell
nothing of how the fight ends: not on the screen, in the page's title, in what
a screen reader is told, in the length left to run, or by a star, an opened
level or new room in the army. When it has, the result SHALL be shown as YOU
WIN, YOU LOSE, DRAW or STALEMATE with the reason in a few words.

#### Scenario: While the fight is shown

- **WHEN** a fight that will be won is on its fourth turn
- **THEN** nothing on the page or said to a reader tells that it will be won or when

#### Scenario: A win

- **WHEN** the last turn of a won fight is shown
- **THEN** the interface says the player wins, how, the stars the fight earned and what it scored

#### Scenario: A loss

- **WHEN** the last turn of a fight lost by the flag is shown
- **THEN** the interface says the player loses and on which turn their flag fell

### Requirement: A Stalemate Is Cut Short

The showing of a fight SHALL stop at the last turn the server says is worth
showing. A fight stopped undecided SHALL there be called a stalemate, saying
why in a few words. Its remaining turns SHALL still be able to be studied.

#### Scenario: Nothing more happens

- **WHEN** a fight in which nothing happens after turn 12 is shown
- **THEN** the showing stops at turn 15 and says STALEMATE
- **AND** turn 40 can be reached when the fight is studied

### Requirement: What Follows A Fight Is One Press

When a fight has been shown the interface SHALL offer one thing first: after a
win the next level, which after the last of Basics is the first of Workshop, after the last of
Workshop is the first of Command, or the map after the last of Command or any of
Freeplay, and otherwise to try again.
Trying again SHALL return to the workshop with the army, the formation and the
type shown as they were left. Fighting again and studying the fight SHALL be
offered beside it.

#### Scenario: After a win

- **WHEN** a player has won level two and presses the first thing offered
- **THEN** level three is shown

#### Scenario: After a loss

- **WHEN** a player has lost and presses the first thing offered
- **THEN** the level is shown ready to be changed, with everything as it was before the fight

#### Scenario: Room for a new type

- **WHEN** a win makes room for another type
- **THEN** the level it opens shows that a type may be added

#### Scenario: The end of Basics

- **WHEN** a player has won the last level of Basics for the first time and presses the first thing offered
- **THEN** the first level of Workshop is shown, where they are offered a sprite to begin a type with

### Requirement: A Fight Is Studied After It Is Shown

A fight that has been shown, and the kept fights of a level, SHALL be able to
be studied on the level's board: played, stopped, stepped forward and back,
and moved to any turn. Choosing one of the player's units SHALL show the cards
it was fought with, the one it acted on marked by more than colour, and what
the turn did with each of the others in words.

#### Scenario: Why a unit did what it did

- **WHEN** a player studying turn 6 chooses one of their units
- **THEN** its cards are shown, the one it acted on marked, and each other says it was passed over, tried or not reached

#### Scenario: A unit that slept

- **WHEN** the unit chosen slept through the turn
- **THEN** no card is marked as acted on and the interface says it was asleep

#### Scenario: Cards changed since

- **WHEN** a player studies the first win of a level after changing the type's rules
- **THEN** the cards shown are those it was fought with, and cannot be changed there

### Requirement: Turns Are Shown In The Order They Are Asked For

Wherever a record is replayed, a turn SHALL be shown only while it is the last
one asked for: an answer that arrives after a later turn was asked for SHALL
not replace it on the screen.

#### Scenario: An answer that comes late

- **WHEN** turn 5 is asked for, then turn 6, and the answer for turn 5 arrives last
- **THEN** turn 6 is shown

#### Scenario: Opening a replay and moving at once

- **WHEN** a replay is opened at its final turn and the viewer goes to its first before the final turn arrives
- **THEN** the first turn is shown and stays shown

### Requirement: Units Slide Between Neighbouring Turns

When the turn shown changes to the one after it or the one before it, every
unit on both SHALL be seen to move from its old square to its new one, and
SHALL arrive no later than halfway to the next turn at the speed being played.
Going to any other turn SHALL place the units at once. A reader who asks for
reduced motion SHALL always have them placed at once.

#### Scenario: A turn played

- **WHEN** a fight or a replay goes from turn 4 to turn 5 and a unit moved
- **THEN** the unit is seen between its two squares, and then on its new one

#### Scenario: Stepping back

- **WHEN** the viewer steps from turn 5 back to turn 4
- **THEN** the unit slides back to where it was on turn 4

#### Scenario: Going to a turn far off

- **WHEN** the viewer moves the scrubber from turn 5 to turn 30, or skips to the end
- **THEN** every unit is on its square of that turn at once

#### Scenario: The fastest speed

- **WHEN** a replay plays at four turns a second
- **THEN** every unit is on its new square before the next turn is shown

#### Scenario: Reduced motion

- **WHEN** the reader's system asks for reduced motion
- **THEN** no unit is seen between two squares

### Requirement: A Slide Survives A Redraw

A screen that is drawn again while units are sliding SHALL go on with the slide
from where it was, neither starting it again nor cutting it short.

#### Scenario: A unit chosen as it moves

- **WHEN** the viewer chooses a unit while the units are sliding
- **THEN** the unit is shown as chosen and the slide ends when it would have

### Requirement: A Fight Is Marked When The Units Arrive

Where units slide into a turn, the marks of what was fought on it SHALL appear
as the units arrive. Where they are placed at once, the marks SHALL be there at
once. What the marks say to a reader SHALL be there from when the turn is shown.

#### Scenario: Two units meet

- **WHEN** a turn is played in which two units meet on a square and fight
- **THEN** the units slide, and the square is marked as fought over as they arrive

#### Scenario: A turn gone to directly

- **WHEN** the viewer goes to that turn from one far off
- **THEN** its marks are drawn with it

### Requirement: Playback Keeps A Steady Beat

A fight being shown, and a replay being played, SHALL show their turns on one
steady beat of 120 to the minute: four beats a turn at half a turn a second,
two at one, one at two, and half a beat at four. How long a turn takes to be
read and drawn SHALL NOT be added to the time between turns.

#### Scenario: A long replay

- **WHEN** thirty turns are played at two turns a second with every answer in time
- **THEN** the thirtieth is shown fifteen seconds after play began, to within a tenth of a second

#### Scenario: The speed changed while playing

- **WHEN** the viewer changes the speed while a replay plays
- **THEN** the next turn is shown on the beat, at the new speed

### Requirement: A Late Turn Waits For The Next Beat

A turn that has not come when it is due SHALL be shown on the first beat after
it comes, with the one before it left up until then. The turns after it SHALL
keep time from there. None SHALL be left out, and none SHALL be shown for less
than its time to make up for it.

#### Scenario: One slow answer

- **WHEN** turn 3 comes 1.2 seconds late in a fight shown at two turns a second
- **THEN** turn 2 stays up, turn 3 is shown on the next beat, and turn 4 half a second after it

### Requirement: Playback Waits While The Page Is Hidden

A replay or a fight SHALL stop going forward while its page is hidden from the
viewer or settings is open over it, and SHALL go on from the same turn when it is seen again.

#### Scenario: Another tab

- **WHEN** the viewer goes to another tab on turn 8 and comes back a minute later
- **THEN** turn 8 is still up, and turn 9 follows on the beat

#### Scenario: Settings is opened

- **WHEN** the viewer opens settings on turn 8 of a replay and closes it ten seconds later
- **THEN** turn 8 is still up, and turn 9 follows on the beat

### Requirement: A New Version Is Announced

When an edit gives a level a version of its own the interface SHALL say so
without stopping the player: what the version is called and which levels keep
the old one. It SHALL offer to change the type everywhere instead. The notice
SHALL be told to a reader, SHALL take the keyboard from nothing, SHALL move no
control but those it stands in the place of, and SHALL go when it is put away or
the level is left.

#### Scenario: The first edit

- **WHEN** a player presses to raise the health of Runner on level six, and levels two and three use it
- **THEN** the health is raised at once and the workshop shows Runner-II
- **AND** a notice says that levels two and three keep Runner, and offers to change it everywhere

#### Scenario: Pressing on

- **WHEN** the player raises the health three times in quick succession
- **THEN** one version is made with all three, and one notice is shown

#### Scenario: Building on without answering

- **WHEN** the player edits, places units and fights without touching the notice
- **THEN** nothing waits for an answer

#### Scenario: It comes as something is about to be pressed

- **WHEN** a player on a phone has taken a type's last card out, and the notice comes as they press for another
- **THEN** the button to add a card is where it was, and a card is added

### Requirement: A Type Can Be Changed Everywhere From The Notice

Choosing to change the type everywhere SHALL put the edits into the version
they were made from. Until the level is left, further edits to that type there
SHALL be made everywhere too, with no new version and no new notice.

#### Scenario: Changing it everywhere

- **WHEN** a player chooses to change Runner everywhere
- **THEN** the workshop shows Runner with the edits, on this level and on every other that uses it

#### Scenario: Editing on

- **WHEN** they then lower its attack on the same level
- **THEN** Runner is changed everywhere and no version is made

### Requirement: The Workshop Offers The Versions A Level Uses

Of a type held in several versions the workshop SHALL offer those the level
uses, or the last made where it uses none, each told apart by its numeral. The
others SHALL be listed where the type is named, with the levels that use each,
and SHALL be able to be brought in from there. A type kept only for other
levels SHALL NOT be offered.

#### Scenario: Only the version in use

- **WHEN** a player whose army holds Runner, Runner-II and Runner-III opens a level whose formation holds only Runner-II
- **THEN** the types to change between hold Runner-II and neither of the others

#### Scenario: Bringing in another version

- **WHEN** the player opens Runner-II's name and chooses Runner from the versions listed there
- **THEN** the workshop shows Runner, and a unit of it can be placed on this level

### Requirement: The Map Is Read By Chapter

The map SHALL show one chapter at a time, under its name, with a way to each of
the others. It SHALL open on the chapter the player has got to. A chapter that
is not open SHALL be shown with its levels locked and SHALL say what opens it.

#### Scenario: A new player's map

- **WHEN** a new player opens the map
- **THEN** Basics is shown with its first level offered and seven locked
- **AND** turning to Workshop shows eight locked levels and says that winning Basics opens them

#### Scenario: From the keyboard

- **WHEN** a player turns from one chapter to another with the keyboard
- **THEN** a reader is told the chapter now shown, and the keyboard is on the way to it

### Requirement: A Level With Given Units Shows Them To Be Read

On a level of Basics the workshop SHALL show the given types, one at a time,
with their statistics and cards as they are read in a fight that is studied. It
SHALL offer no way to change, add, name or remove a type. A card SHALL be read
out in words as any card is.

#### Scenario: Reading a card

- **WHEN** a player on the third level of Basics points at a given unit's first card
- **THEN** its sentence is shown, and nothing offers to change it

#### Scenario: Nothing to design

- **WHEN** a level of Basics is open
- **THEN** no statistic can be pressed and no tray of icons or sprites is offered

### Requirement: Given Units Are Arranged On The Board

Units of a Basics level SHALL be moved and given the flag as any are. Where the
level gives an exact set the interface SHALL offer neither to add a unit nor to
take one back, and SHALL show no budget. Where it gives a roster it SHALL offer
both, with the budget in blocks.

#### Scenario: An exact set

- **WHEN** a player presses an empty square on the second level with no unit chosen
- **THEN** no unit is added

#### Scenario: A roster

- **WHEN** a player chooses a type on the fifth level and presses a free square of their half
- **THEN** a unit of it stands there and the budget is less by its cost

### Requirement: Multiplayer Is Offered Only Where The Server Offers It

A server SHALL say, to any client that asks who it is signed in as, whether
multiplayer is offered. Where it is not, the interface SHALL show no link to the
lobby or to any game on any screen, and an address of the lobby, an armoury or a
seat SHALL lead to where a player arrives.

#### Scenario: A server that offers it

- **WHEN** a player opens the map or a level on a server started with `bgcapiserver`
- **THEN** the way to multiplayer is there, as before

#### Scenario: A server that does not

- **WHEN** a player opens the map, a level, settings or the result of a fight on a server that does not offer multiplayer
- **THEN** nothing on the screen names multiplayer or leads to it

#### Scenario: By its address

- **WHEN** the lobby's address is opened on a server that does not offer multiplayer
- **THEN** the player is where a save is chosen

### Requirement: A Card That Cannot Work Says So

A card in the workshop that can never act, whose unit's figures never meet it, that
asks about a squad that does not report, that reports too late, or whose order nobody
carries out SHALL say so on its face by a word as well as by its look. Opened, it
SHALL say in a sentence what is in its way, naming the card by its number, the squad
by its name or the least the unit has, and what would mend it. A reader SHALL be told
the same with the card.

#### Scenario: An order that is never given

- **WHEN** the workshop shows a headquarters whose second card orders a squad that its first always orders
- **THEN** the second card says that it is never reached, and opened says that card 1 always orders that squad first and that it should be above it

#### Scenario: By keyboard and on a phone

- **WHEN** a card with a warning is reached from the keyboard, or opened in a window of 360 by 640
- **THEN** a reader is told what is in its way, and nothing on the screen scrolls

#### Scenario: A card another blocks

- **WHEN** a card can never act because of one above it
- **THEN** the word on its face is "blocked"

#### Scenario: A card the figures rule out

- **WHEN** a unit that holds 14 energy has the card "when my energy is below 2, sleep 1 turn"
- **THEN** the word on its face is "unmet", and opened it says that the unit never begins a turn with less than 2 energy

### Requirement: A Card's Warning Follows The Army And Stops Nothing

What is said of a card SHALL follow every change of its type's cards, of another
type's cards and of the formation. It SHALL NOT stop anything from being changed,
kept or fought. It SHALL NOT be said of the cards of a unit given in Basics, or of
a fight being studied.

#### Scenario: Moved above

- **WHEN** the player moves the second card above the first
- **THEN** neither card has a warning

#### Scenario: Mended in another type

- **WHEN** a headquarters' card warns that the Lances do not report, and the player gives the Lance the report as its first card and goes back to the headquarters
- **THEN** the card has no warning

#### Scenario: Fighting all the same

- **WHEN** a type in the formation has a card with a warning
- **THEN** the level can be fought, as it could without

### Requirement: An Account Is Shown Only Where There May Be Another

A server SHALL say, to any client that asks who it is signed in as, whether it only
ever has one player. Where it has, the interface SHALL show no user name and no way
to sign out on any screen. Anywhere else both SHALL be shown as they are.

#### Scenario: A server with one player

- **WHEN** a player opens the saves, the map, a level or settings on a server that says it has one player
- **THEN** nothing on the screen names the account or offers to sign out

#### Scenario: Any other server

- **WHEN** a player opens the map or a level on a server started with `bgcapiserver`
- **THEN** their name and the way to sign out are there, as before

### Requirement: The First Attack Is Explained Where It Is Fought

Where a turn being shown for the first time carries an account of its attack, the
fight SHALL wait on that turn once its units have met and its blows are marked, and
speech bubbles over the board SHALL explain the account, one at a time: compute,
energy spent, energy got back, the health of the player's unit and the health of the
opponent's. Each SHALL point at the unit it is about, which SHALL be marked as chosen.

#### Scenario: Reaching the first attack

- **WHEN** a player fights the first level of Basics unchanged and its fifth turn is shown
- **THEN** the units are seen to meet, the fight waits, and a bubble pointing at the Pawn explains its compute as the first of five

#### Scenario: Going through them

- **WHEN** the player presses NEXT on each of the five
- **THEN** each is shown in its turn, the last pointing at the opponent's unit, and after it the fight goes on

#### Scenario: Another level

- **WHEN** the first attack of the second level is shown
- **THEN** nothing is explained and the fight does not wait

### Requirement: A Bubble Shows The Sum

Each bubble SHALL show its value before the turn, a line for each thing that was added
or taken with its amount and how that amount is worked out, and the value after. The
numbers SHALL be those of the fight being shown.

#### Scenario: Energy spent

- **WHEN** the bubble of energy spent is shown for the first level as it opens
- **THEN** it says that the Pawn held 2, that thinking took 0, that its step took 1 as a quarter of its health of 4, that its strike took 1 as its attack is 1, and that 0 is left

#### Scenario: Energy got back

- **WHEN** the next bubble is shown
- **THEN** it says that 0 was left, that up to 2 comes back at the end of every turn, and that the Pawn holds 2, the most it can

#### Scenario: Compute that costs nothing yet

- **WHEN** the bubble of compute is shown for a turn on which the meter did not fill
- **THEN** it says how many ticks the Pawn thought for, that its compute of 3 makes a meter of 300, how full that is, and that thinking costs 1 energy each time it fills

#### Scenario: A strike it could not pay for

- **WHEN** the Pawn had no energy left to strike with
- **THEN** the bubble of energy spent says so, and that of the opponent's health says that nothing was taken from it and why

### Requirement: An Explanation Is Gone Through By The Player

A bubble SHALL stay until the player goes on. It SHALL say which it is of how many, and
offer the next, the one before and to close them all, which goes on with the fight.
Skipping SHALL still go to the end of the fight. It SHALL be able to be worked by
mouse, by finger and from the keyboard alone, where Escape closes it, and a reader
SHALL be told what each says.

#### Scenario: From the keyboard

- **WHEN** the first bubble is shown
- **THEN** the keyboard is on what shows the next, and a reader is told the bubble's heading and its lines

#### Scenario: Closing them

- **WHEN** the player closes the second bubble
- **THEN** no more are shown and the fight goes on

#### Scenario: Skipping

- **WHEN** the player skips while a bubble is shown
- **THEN** the bubble goes and the last turn is shown with the result

#### Scenario: Leaving

- **WHEN** the player goes to the map while a bubble is shown and opens the level again
- **THEN** the level is ready to be fought, with no bubble

#### Scenario: Fighting again

- **WHEN** the player fights the first level a second time
- **THEN** the first attack is explained again

### Requirement: A Bubble Fits And Tells Nothing Of The End

A bubble SHALL be whole on the screen, and nothing SHALL scroll, at 360 by 640 and at
1280 by 720, wherever on the board the attack is. It SHALL leave the unit it points at
in sight. It SHALL say nothing of how the fight ends or when.

#### Scenario: On a phone

- **WHEN** the five are gone through at 360 by 640, with the attack in the middle of the board, at its top edge and at each side
- **THEN** each is whole, its unit is in sight and nothing scrolls

#### Scenario: While the end is not told

- **WHEN** any bubble is shown
- **THEN** nothing on the page or said to a reader tells that the fight will be won or on which turn

### Requirement: Every Button Has An Icon And Words

Every button, and every link drawn as one, SHALL show an icon and its words
together, on every screen and at every size of window, but for those that `Some
Buttons Are A Picture Alone` names. A button SHALL be named to a reader by its
words, and its icon SHALL NOT be read out.

#### Scenario: Any screen

- **WHEN** every button of the sign-in, lobby, armoury, replay, map, level, workshop, saves and settings screens is looked at
- **THEN** each has an icon and at least one word, or is one of those named as a picture alone

#### Scenario: On a phone

- **WHEN** a level is opened in a window of 360 by 640
- **THEN** its buttons still have both, none is cut off, and nothing on the screen scrolls

#### Scenario: Words that change

- **WHEN** a player presses play in a replay and the button becomes pause
- **THEN** the icon and the word have both changed

#### Scenario: By a screen reader

- **WHEN** a reader reaches the button that starts a fight
- **THEN** it is told the button's words, and nothing of its icon

### Requirement: Some Buttons Are A Picture Alone

Only these buttons MAY show no words: a sprite, type or squad to choose by its
picture; a pair that makes what stands beside it smaller or larger; a pair of
arrows that moves what it stands on up or down a list; a number or
signal to choose; and, in a window less than 900 wide, the settings button. Each
SHALL be named to a reader.

#### Scenario: Setting a statistic

- **WHEN** a player looks at the buttons either side of a statistic's blocks
- **THEN** each shows a minus or a plus, and a reader is told which statistic it lowers or raises

#### Scenario: Settings on a wide screen

- **WHEN** a player looks at the settings button in a window of 1280 by 720
- **THEN** it shows the gear and the word "Settings"

#### Scenario: The arrows of a card

- **WHEN** a reader reaches the arrows of the second card
- **THEN** it is told that one moves rule 2 up and the other moves rule 2 down

### Requirement: Button Icons Are Drawn Alike

A button's icon SHALL be drawn in pixels, in the colour of its button's words, and
never as a character of a typeface or an emoji. The same action SHALL have the
same icon on every screen, and no two icons SHALL have the same shape.

#### Scenario: The same action on two screens

- **WHEN** a player closes the hint on a level and then closes settings
- **THEN** both buttons have the same icon

#### Scenario: Two devices

- **WHEN** the same screen is opened on a phone and on a computer with other typefaces
- **THEN** the icons are the same pictures

#### Scenario: A button that is off

- **WHEN** a button cannot be pressed
- **THEN** its icon is dimmed as its words are

### Requirement: The Whole Set Of Sprites Can Be Looked Through

Where a sprite is chosen every sprite of the set SHALL be offered and be
reachable by pointer, by finger and by keyboard. Where the choice opens for a
type that has a sprite, that sprite SHALL be in sight and shown as the one chosen.

#### Scenario: On a phone

- **WHEN** a player opens the choice of a sprite on a level in a window of 360 by 640
- **THEN** all of them can be reached by turning pages, and nothing on the screen scrolls

#### Scenario: The sprite a type has

- **WHEN** a player opens the looks of a type whose sprite is the last of the set
- **THEN** the page that sprite is on is the one shown, with the sprite marked as chosen

### Requirement: The Largest Board Fits A Phone

The whole of a 16 by 16 board SHALL be in view at once on a level, without
scrolling or zooming, in a window of 360 by 640, in a browser and in the
Android app. It SHALL be as wide as the window allows.

#### Scenario: Preparing a level on a phone

- **WHEN** a level is opened in a window of 360 by 640 on the side that shows the board
- **THEN** all 256 squares are in the window, each square is at least 20 pixels wide, and nothing scrolls

#### Scenario: Watching a fight on a phone

- **WHEN** a fight is shown in a window of 360 by 640
- **THEN** all 256 squares stay in the window throughout

#### Scenario: Choosing where an order leads

- **WHEN** the card for an order to go to a square is opened in a window of 360 by 640
- **THEN** the small board on it shows all 16 columns and rows within the card, and nothing scrolls

### Requirement: A Finger Shows The Square It Is On

Where units are placed on a level, a finger held on the board SHALL mark the
square under it and name its column and row where the finger does not cover them.
The choice SHALL be made where the finger is lifted, and lifting it off the board
SHALL choose nothing.

#### Scenario: Correcting a press

- **WHEN** a player presses a square, slides to the one beside it and lifts the finger there
- **THEN** the unit is placed on the square the finger was lifted from, and not on the one first pressed

#### Scenario: Changing one's mind

- **WHEN** a player presses a square and lifts the finger outside the board
- **THEN** nothing is placed, moved or chosen

#### Scenario: Dragging a unit

- **WHEN** a unit is dragged with a finger
- **THEN** the square it would be dropped on is marked and named in the same way

#### Scenario: A quick tap

- **WHEN** a player taps a square
- **THEN** that square is chosen as it was before

### Requirement: The Board Can Be Zoomed In On

On a level whose board is more than 8 squares either way, a player SHALL be able to zoom in on 8 by 8 squares of it at a place they choose, and to zoom out to the whole board. The choice SHALL last until the player changes it or opens another level.

#### Scenario: Choosing where

- **WHEN** a player presses Zoom in and then a place on the board
- **THEN** the 8 by 8 squares around that place fill the board's room, moved as little as keeps them on the board

#### Scenario: On a phone

- **WHEN** the board is zoomed in on in a window of 360 by 640
- **THEN** each square is at least 40 pixels wide and nothing scrolls

#### Scenario: Zooming out

- **WHEN** the player presses Zoom out
- **THEN** the whole board is in view again

#### Scenario: Through a fight

- **WHEN** a fight is started, shown and studied while the board is zoomed in on
- **THEN** the same squares stay in view, except while an attack is being explained

#### Scenario: From the keyboard

- **WHEN** a player on the board presses Z
- **THEN** it is zoomed in around the keyboard's square, or zoomed out if it was zoomed in, and the view follows that square as it moves

### Requirement: Two Fingers Zoom The Board

On a level whose board can be zoomed in on, moving two fingers apart or together on it SHALL zoom in and out, between the whole board and 8 by 8 squares. What is between the fingers SHALL stay between them as far as the board's edges allow. The pinch SHALL choose, place and move nothing, and SHALL leave the size of the page alone.

#### Scenario: Pinching in

- **WHEN** a player moves two fingers apart on the whole board and lifts them
- **THEN** the squares that were between them are in view, larger, and the part in view settles on whole squares

#### Scenario: No closer than 8 squares

- **WHEN** the fingers are moved further apart than 8 by 8 squares would take
- **THEN** 8 by 8 squares are in view

#### Scenario: Pinching out

- **WHEN** a player moves two fingers together until the whole board is in view
- **THEN** the board is no longer zoomed in on

#### Scenario: A finger on a unit

- **WHEN** the first finger of a pinch comes down on one of the player's units
- **THEN** the unit is neither moved nor chosen

### Requirement: The Boards Of A Multiplayer Game Are Zoomed With Two Fingers

On the board an army is set up on, the board shown while setups are waited for and the board of a replay, where it is more than 8 squares either way, two fingers SHALL zoom as they do on a level, and a button SHALL go back to the whole. Dragging a zoomed board SHALL move the view, and units SHALL be worked with as on the whole board. The part in view SHALL last until another game is opened.

#### Scenario: Setting up an army

- **WHEN** a player pinches in on the board they are setting up, from one of their units
- **THEN** the squares between their fingers are larger, and no unit is moved or taken back

#### Scenario: Through a replay

- **WHEN** a replay is zoomed in on and the next turn is shown
- **THEN** the same squares are in view

#### Scenario: A choice made elsewhere

- **WHEN** a unit that is out of view is chosen from the list, or the keyboard's square leaves the view
- **THEN** the view moves as little as brings it in

#### Scenario: A board that is not square

- **WHEN** a board of 16 by 10 is zoomed in on
- **THEN** the board takes the same room on the page as before

### Requirement: A Zoomed Board Can Be Moved And Played On

While the board is zoomed in on, dragging it SHALL move the view, and a small map SHALL show the whole board, where its units are and which part is in view. Pressing the map SHALL move the view there. A unit SHALL be chosen, placed and dragged as on the whole board, and nothing out of view SHALL be chosen.

#### Scenario: Looking elsewhere

- **WHEN** a player drags the board from a square with none of their units to be moved
- **THEN** the view follows, settles on whole squares within the board, and nothing is chosen or placed

#### Scenario: Moving a unit across the board

- **WHEN** a player picks a unit up, drags the board and presses a square that was out of view
- **THEN** the unit stands on that square

#### Scenario: Dropping a unit out of view

- **WHEN** a unit is dragged past the edge of what is in view and let go
- **THEN** it stands where it was

#### Scenario: Pressing the map

- **WHEN** a player presses a place on the small map
- **THEN** the squares around that place are in view

### Requirement: A Card Has Arrows That Move It

Every card in a type's list that can be changed SHALL show an up and a down
arrow at its right-hand end, each of which moves it one place, without opening it
and keeping it in sight. An arrow that cannot move its card SHALL stay where it is,
greyed out, and do nothing. Dragging and the keyboard SHALL move cards as well.

#### Scenario: Where the arrows are

- **WHEN** a player looks at a list in which one card has its cost shown, one a warning and one neither
- **THEN** the arrows are the last thing at the right of every card, one above the other and in line from card to card, with the cost and the warning to their left

#### Scenario: Moving a card up

- **WHEN** a player presses the up arrow of the third card
- **THEN** it is the second, the card that was second is the third, no card is opened, and the next fight tries them in that order

#### Scenario: The ends of the list

- **WHEN** a player looks at a list of three cards
- **THEN** each card has both arrows, and only the up arrow of the first and the down arrow of the third are greyed out

#### Scenario: An arrow that is greyed out

- **WHEN** a player presses the up arrow of the first card
- **THEN** the order is as it was and no card is opened

#### Scenario: Only one card

- **WHEN** a type has one card
- **THEN** it shows both arrows, both greyed out

#### Scenario: Onto another page

- **WHEN** a player presses the up arrow of the first card of the second page
- **THEN** the card is moved one place up and the page it is now on is shown

#### Scenario: On a phone

- **WHEN** a list holding the widest card there can be is shown in a window of 360 by 640
- **THEN** both arrows are on every card, nothing on a card is cut off and nothing on the screen scrolls

#### Scenario: Cards that cannot be changed

- **WHEN** a player studies a fight and reads the cards a unit fought with
- **THEN** they have no arrows
