# Tasks

## 1. No filling

- [x] 1.1 Take the filling out of `_proposal`, with the helpers nothing else uses; verify in `test_campaign_service.py` that a level opened after a win holds the units of the one before and no others, with a type costing one point just added, in Workshop, Command, Freeplay and Hacker and in a hardcore save
- [x] 1.2 Verify that the first level of Workshop and of Hacker still begins with one unit carrying the flag, that every level of Basics opens as it did, and that what is copied is still held to the level's budget, types and versions
- [x] 1.3 Have the HTTP tests and browser walks that counted on the filling place the units they need, and verify that each still checks what it did
- [x] 1.4 Bring `MODULE_DESCRIPTION.md`, `README.md` and the rows of `SPEC_COVERAGE.md` into line; verify that none still says a formation is filled up, and that each test named exists

## 2. Clear

- [x] 2.1 Verify in `test_campaign_service.py` and `test_campaign_http.py` that an empty formation is kept and read back empty, that it is refused on a level of an exact set, that no other level's is changed, and that putting it back gives what the level began with
- [x] 2.2 Add **Clear** to a level's tools, taking every unit back at one press, and not there with no units or on an exact set; verify in `campaign_formation.cjs`, by mouse, by finger and from the keyboard alone, that the board is then empty and nothing is asked
- [x] 2.3 Say "Put back the formation this level began with" for Reset; verify in `campaign_formation.cjs` that it brings back a cleared level's units
- [x] 2.4 Verify that the tools fit at 360 by 640 and 1280 by 720 with every other tool there, and on a level of Hacker, by the walks that measure the screen
- [x] 2.5 Say in `README.md` what **Clear** and **Reset** each do, and add the new requirement and its tests to `SPEC_COVERAGE.md`; verify against the screen

## 3. Together

- [x] 3.1 Run the whole suite, browser walks included, and verify that it passes
