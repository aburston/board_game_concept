#!/usr/bin/env bash
# Play the seventh series: games 221-240 on the default board under the
# programmed rules, in the draw the `programmable-units` change fixed before
# the first game was played; and games 241-245, the five pairings with a
# stock seat played again under the array the `default-army-that-plays`
# change gave the game; and game 246, the mirror again once the Scout's
# explorer went round the enemies it knows of; and game 247, the mirror once
# more with ties for the nearest square settled towards each seat's own edge;
# and games 251-270, the eighth series: the whole draw again under the
# default that plays, the Scout's explorer, the contact rule and the tie-break;
# and games 281-285, the five pairings with a stock seat once more, under the
# default programs rewritten with the preprocessor (`add-program-preprocessor`);
# and games 301-320, the ninth series: the whole draw once more with every
# program - the catalogue's and the doctrines' - rewritten for the Forth
# stack machine (`forth-unit-machine`); and games 321-340, the tenth series:
# the whole draw once more with every program written in C and compiled to
# the machine (`programs-in-c`).
#
# Each game is one `arena.py` invocation and writes its own log, so the series
# can be resumed: a game whose log already ends in an outcome line is skipped.
# Run from anywhere; the games are played out of the repository root.
#
#   matches/series.sh            # every game not yet played
#   matches/series.sh 225 226    # just these
#   PARALLEL=4 matches/series.sh # this many games at once

set -u
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-$(command -v python3)}"
if [ -x venv/bin/python ]; then PYTHON=venv/bin/python; fi
BOTS=src/board_game_concept/campaign/doctrines
PARALLEL="${PARALLEL:-1}"

# game number, player 1, player 2
DRAW="
221 garrison   garrison
222 advance    garrison
223 flag_hunt  garrison
224 screen     garrison
225 flag_hunt  lancers
226 flag_hunt  heavies
227 flag_hunt  runners
228 flag_hunt  bulwark
229 flag_hunt  executioner
230 flag_hunt  fugitive
231 lancers    heavies
232 lancers    runners
233 lancers    bulwark
234 heavies    runners
235 heavies    bulwark
236 runners    bulwark
237 executioner lancers
238 fugitive   executioner
239 flag_hunt  flag_hunt
240 advance    advance
241 garrison   garrison
242 advance    garrison
243 flag_hunt  garrison
244 screen     garrison
245 flag_hunt  flag_hunt
246 flag_hunt  flag_hunt
247 flag_hunt  flag_hunt
251 garrison   garrison
252 advance    garrison
253 flag_hunt  garrison
254 screen     garrison
255 flag_hunt  lancers
256 flag_hunt  heavies
257 flag_hunt  runners
258 flag_hunt  bulwark
259 flag_hunt  executioner
260 flag_hunt  fugitive
261 lancers    heavies
262 lancers    runners
263 lancers    bulwark
264 heavies    runners
265 heavies    bulwark
266 runners    bulwark
267 executioner lancers
268 fugitive   executioner
269 flag_hunt  flag_hunt
270 advance    advance
281 flag_hunt  flag_hunt
282 flag_hunt  garrison
283 advance    flag_hunt
284 flag_hunt  lancers
285 flag_hunt  heavies
301 garrison   garrison
302 advance    garrison
303 flag_hunt  garrison
304 screen     garrison
305 flag_hunt  lancers
306 flag_hunt  heavies
307 flag_hunt  runners
308 flag_hunt  bulwark
309 flag_hunt  executioner
310 flag_hunt  fugitive
311 lancers    heavies
312 lancers    runners
313 lancers    bulwark
314 heavies    runners
315 heavies    bulwark
316 runners    bulwark
317 executioner lancers
318 fugitive   executioner
319 flag_hunt  flag_hunt
320 advance    advance
321 garrison   garrison
322 advance    garrison
323 flag_hunt  garrison
324 screen     garrison
325 flag_hunt  lancers
326 flag_hunt  heavies
327 flag_hunt  runners
328 flag_hunt  bulwark
329 flag_hunt  executioner
330 flag_hunt  fugitive
331 lancers    heavies
332 lancers    runners
333 lancers    bulwark
334 heavies    runners
335 heavies    bulwark
336 runners    bulwark
337 executioner lancers
338 fugitive   executioner
339 flag_hunt  flag_hunt
340 advance    advance
"

played() {
    local log="matches/logs/game_$1.log"
    [ -f "$log" ] && grep -Eq '^  (game over|undecided after|not played)' "$log"
}

play() {
    local game=$1 p1=$2 p2=$3
    if played "$game"; then
        echo "game $game already played, skipping"
        return
    fi
    "$PYTHON" matches/arena.py --game "$game" \
        --p1 "$BOTS/$p1.yaml" --p2 "$BOTS/$p2.yaml" > "matches/logs/series_$game.out" 2>&1
    echo "game $game: $(grep -E '^  (game over|undecided after|not played)' "matches/logs/game_$game.log" || echo 'did not finish')"
}

mkdir -p matches/logs
wanted=("$@")
running=0
while read -r game p1 p2; do
    [ -z "$game" ] && continue
    if [ ${#wanted[@]} -gt 0 ]; then
        case " ${wanted[*]} " in *" $game "*) ;; *) continue ;; esac
    fi
    play "$game" "$p1" "$p2" &
    running=$((running + 1))
    if [ "$running" -ge "$PARALLEL" ]; then
        wait -n 2>/dev/null || wait
        running=$((running - 1))
    fi
done <<< "$DRAW"
wait
