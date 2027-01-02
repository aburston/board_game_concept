# Bash completion for `bgc` and for the names its commands can have of their own.
#
# Source this file, or drop it where your shell reads completions from:
#
#     source /path/to/completions/bgc.bash
#
# A game is looked for in the directory the command is run in, or in
# BOARD_GAME_HOME, so that is where the numbers offered here come from: `bgc
# list` names them.

_bgc_words() {
    local command=$1 at=$2 current=${COMP_WORDS[COMP_CWORD]}
    local previous=${COMP_WORDS[COMP_CWORD-1]} words=
    case $command in
        client)
            case $at in
                1) words=$(bgc list 2> /dev/null) ;;
                2) words=$(bgc list "$previous" 2> /dev/null) ;;
            esac ;;
        observer) [ "$at" = 1 ] && words=$(bgc list 2> /dev/null) ;;
        server)
            case $previous in
                -g|--game-number) words=$(bgc list 2> /dev/null) ;;
                *) words='-g --game-number -h --help' ;;
            esac ;;
        apiserver)
            words='--host --port --base-path --one-player --no-multiplayer' ;;
    esac
    COMPREPLY=($(compgen -W "$words" -- "$current"))
}

_bgc() {
    if [ "$COMP_CWORD" = 1 ]; then
        COMPREPLY=($(compgen -W 'apiserver server client observer list help' \
                     -- "${COMP_WORDS[1]}"))
    else
        _bgc_words "${COMP_WORDS[1]}" $((COMP_CWORD - 1))
    fi
}
_bgc_role() { _bgc_words "${1##*bgc}" "$COMP_CWORD"; }

complete -F _bgc bgc
complete -F _bgc_role bgcclient bgcobserver bgcserver bgcapiserver
