# SPDX-License-Identifier: AGPL-3.0-only
# Only the desktop PTY uses this file. Preserve aliases and shell functions.
if [[ -r "$HOME/.bashrc" ]]; then
    source "$HOME/.bashrc"
fi
if [[ ${TRINITY_PROMPT:-} != native ]]; then
    PS1='\[\e[2m\]\D{%H:%M:%S}\[\e[22m\]  \[\e[1m\]\w\[\e[22m\]  \$ '
    PS2='          > '
fi

# Use the matching desktop-hub when this is part of Trinity. Keep any user command.
if [[ ${BASH_SOURCE[0]} == /usr/lib/trinity/desktop-terminal/desktop.bash ]]; then
    _trinity_hub=/usr/bin/desktop-hub
else
    _trinity_hub=${BASH_SOURCE[0]%/*}/../desktop-hub
fi
if [[ -f $_trinity_hub && -x $_trinity_hub ]] && ! type desk &>/dev/null; then
    function desk {
        "$_trinity_hub" --task "$@"
    }
fi
