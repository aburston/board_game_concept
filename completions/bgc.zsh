# Zsh completion for `bgc` and for the names its commands can have of their own.
#
# Source this file after compinit:
#
#     autoload -Uz compinit && compinit
#     source /path/to/completions/bgc.zsh
#
# A game is looked for in the directory the command is run in, or in
# BOARD_GAME_HOME, so that is where the numbers offered here come from: `bgc
# list` names them.

_bgc() {
    local command=${${words[1]:t}#bgc} at=$((CURRENT - 1)) before=${words[CURRENT-1]}
    if [[ -z $command ]]; then
        if (( at == 1 )); then
            compadd -- apiserver server client observer list help
            return
        fi
        command=${words[2]} at=$((at - 1))
    fi
    case $command in
        client)
            case $at in
                1) compadd -- ${(f)"$(bgc list 2> /dev/null)"} ;;
                2) compadd -- ${(f)"$(bgc list $before 2> /dev/null)"} ;;
            esac ;;
        observer) (( at == 1 )) && compadd -- ${(f)"$(bgc list 2> /dev/null)"} ;;
        server)
            if [[ $before == (-g|--game-number) ]]; then
                compadd -- ${(f)"$(bgc list 2> /dev/null)"}
            else
                compadd -- -g --game-number -h --help
            fi ;;
        apiserver)
            compadd -- --host --port --base-path --one-player --no-multiplayer ;;
    esac
}

compdef _bgc bgc bgcclient bgcserver bgcobserver bgcapiserver
