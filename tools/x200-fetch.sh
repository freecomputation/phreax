#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Run as the MATE desktop user from the Trinity checkout.
set -eu
PATH=/usr/bin:/bin
export PATH
unset LSB_OS_RELEASE BASH_ENV ENV distro
profile="$PWD/tools/x200-neofetch.conf"
if [ ! -r "$profile" ] || [ "$(id -u)" = 0 ]; then
    echo 'Run from the Trinity checkout as your ordinary desktop user.' >&2
    exit 1
fi

# Prefer the locally checked Ecne package when the lab has staged it.
# A separate checkout can use the distribution's installed Neofetch.
local_copy=build/lab/work/x200-development/extract/usr/bin/neofetch
if [ -f "$local_copy" ]; then
    expected=771169de730ef88d1b0abc3bfa579f287508bbc7054282e08e63424802d1627d
    if ! printf '%s  %s\n' "$expected" "$local_copy" | sha256sum -c --status -; then
        echo 'The staged Neofetch differs from the reviewed Ecne build.' >&2
        exit 1
    fi
    tool="$PWD/$local_copy"
elif [ -x /usr/bin/neofetch ]; then
    tool=/usr/bin/neofetch
else
    echo 'Neofetch is optional. Use the Trisquel package for this comparison.' >&2
    exit 1
fi

exec /bin/bash "$tool" --stdout --config "$profile"
