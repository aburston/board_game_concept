# Spec Delta

## MODIFIED Requirements

### Requirement: A Chapter Opens The Next

The first levels of Basics and of Hacker SHALL be open to every campaign, and
each later one of either SHALL open when the one before it is first won, and in no other way. Winning the last level of Basics
SHALL open the first step of Workshop, and winning the last step SHALL open the
first level of Command and the first eight of Freeplay. Until Workshop is open an account SHALL be refused a type in its
army, being told which level opens it.

#### Scenario: From Basics to Workshop

- **WHEN** an account wins the eighth level of Basics for the first time
- **THEN** the first step of Workshop may be fought and a type may be added

#### Scenario: Trying to go ahead

- **WHEN** a new account that has won two levels of Basics asks to fight the fourth, the first step or a doctrine
- **THEN** each is refused, saying what must be won first

#### Scenario: A type too soon

- **WHEN** a new account adds a type to its army
- **THEN** it is refused, saying that winning Basics opens it

#### Scenario: From Workshop to Command

- **WHEN** an account wins the last step of Workshop for the first time
- **THEN** the first level of Command and the first eight levels of Freeplay may be fought, and no other level of either

#### Scenario: Straight to Hacker

- **WHEN** an account that has won nothing fights the first level of Hacker and wins
- **THEN** the second level of Hacker is open, and every other chapter is as it was

### Requirement: A Kept Fight Carries The Army It Was Fought With

A kept fight SHALL say, for each of the player's types that fought in it, its
sprite, its statistics and its rules as conditions and actions, or for a level
of Hacker its program as it was written, as they were when it was fought. It SHALL say nothing of the opponent's compute or
programs.

#### Scenario: A type changed since

- **WHEN** an account changes a type's rules after a fight and reads the kept fight
- **THEN** it reads the rules the type was fought with

#### Scenario: The opponent's programs

- **WHEN** an account reads a kept fight
- **THEN** no opposing type's compute or program is in it

#### Scenario: Code changed since

- **WHEN** an account edits a type's program after a Hacker fight and reads the kept fight
- **THEN** it reads the program the type was fought with
