# Tasks

## 1. No filling

- [ ] 1.1 Take the filling out of `_proposal`, with the helpers nothing else uses; verify in `test_campaign_service.py` that a level opened after a win holds the units of the one before and no others, with a type costing one point just added, in Workshop, Command, Freeplay and Hacker and in a hardcore save
- [ ] 1.2 Verify that the first level of Workshop and of Hacker still begins with one unit carrying the flag, that every level of Basics opens as it did, and that what is copied is still held to the level's budget, types and versions
- [ ] 1.3 Have the HTTP tests and browser walks that counted on the filling place the units they need, and verify that each still checks what it did
- [ ] 1.4 Bring `MODULE_DESCRIPTION.md`, `README.md` and the rows of `SPEC_COVERAGE.md` into line; verify that none still says a formation is filled up, and that each test named exists

## 2. Clear

- [ ] 2.1 Verify in `test_campaign_service.py` and `test_campaign_http.py` that an empty formation is kept and read back empty, that it is refused on a level of an exact set, that no other level's is changed, and that putting it back gives what the level began with
- [ ] 2.2 Add **Clear** to a level's tools, asking in the bar with the number of units, and not there with no units or on an exact set; verify in `campaign_formation.cjs`, by mouse, by finger and from the keyboard alone, both answers, `Esc`, and that the keyboard is first on **Keep**
- [ ] 2.3 Say "Put back the formation this level began with" for Reset; verify in `campaign_formation.cjs` that it brings back a cleared level's units
- [ ] 2.4 Verify that the tools and the question fit at 360 by 640 and 1280 by 720 with every other tool there, and on a level of Hacker, by the walks that measure the screen
- [ ] 2.5 Say in `README.md` what **Clear** and **Reset** each do, and add the new requirement and its tests to `SPEC_COVERAGE.md`; verify against the screen

## 3. Together

- [ ] 3.1 Run the whole suite, browser walks included, and verify that it passes
