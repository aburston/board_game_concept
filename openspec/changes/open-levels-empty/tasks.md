# Tasks

## 1. The campaign

- [ ] 1.1 Have a level with no kept formation read as empty, except an exact level of Basics, which is still its `opens_with`; take out the filling and the helpers nothing else uses; verify in `test_campaign_service.py` that a level opened after a win is empty in Workshop, Command, Freeplay and Hacker, in an ordinary and a hardcore save
- [ ] 1.2 Give the flag to a unit placed on a formation that has no units; verify that a second unit does not take it, and that taking back the carrier while others stand leaves none
- [ ] 1.3 Verify that a formation changed or fought with is kept, that resetting one leaves it empty, and that resetting an exact level puts its units back
- [ ] 1.4 Verify that a version made on a level with no units is the one offered and placed there, and that a removed type cannot be placed on a later level
- [ ] 1.5 Verify that taking the ready made pair on the first level of Command still places its units, and that none are there before
- [ ] 1.6 Bring `MODULE_DESCRIPTION.md`, the routes in `README.md` and the campaign's rows of `SPEC_COVERAGE.md` into line; verify that none still says a formation is proposed or filled in, and that each test named exists

## 2. Basics

- [ ] 2.1 Reword the hints and comments of levels 5 to 8 that speak of units already on the board, and say in `campaign/__init__.py` what `opens_with` is for on each half; verify that `test_campaign_basics.py` still holds every line and lesson to its rules
- [ ] 2.2 Verify that levels 1 to 4 open as they did, that 5 to 8 open empty and cannot be fought until a unit is placed, that each is still won by its shipped formation, and that the difficulty measure gives the shares it gave

## 3. The screen

- [ ] 3.1 Say "Take every unit back" for Reset where the level is not exact, and keep its words where it is; verify in `campaign_formation.cjs`
- [ ] 3.2 Verify by mouse, by finger and from the keyboard alone that an empty level says how to place a unit, that the first one placed is shown with the flag, and that FIGHT can then be pressed
- [ ] 3.3 Have the other browser walks and the HTTP tests place the units they need, by one shared helper, and verify that each still checks what it did
- [ ] 3.4 Say in `README.md` that a level opens empty and what Reset does, and bring the screen's rows of `SPEC_COVERAGE.md` into line; verify against the screen

## 4. Together

- [ ] 4.1 Run the whole suite, browser walks included, and verify that it passes
