#!/bin/sh
# Fixed serial protocol for the disposable guest. One client, one outstanding request.
set -eu
test -f /lab/trinity-vm
version=$1
generation=$2
fault=$3
trigger=$4
case "$version" in A|B) ;; *) exit 60 ;; esac

last=0
square=0
total=0
if test -s effects; then
    tail -n 1 effects > latest
    read -r last square total old_generation old_pid old_version < latest
    test "$square" = "$((last * last))" || exit 61
    test "$total" = "$((last * (last + 1) * (2 * last + 1) / 6))" || exit 62
fi
# B prepares the next result in advance. A keeps the last two accumulator values.
upcoming=$((total + (last + 1) * (last + 1)))
echo "READY $$ $version $generation $last $square $total"

while read -r command n; do
    case "$command" in
        END)
            test "$n" = "$last" || exit 63
            echo "CLOSED $$ $last"
            exit 0 ;;
        ADD) ;;
        *) exit 64 ;;
    esac
    if test "$n" = "$last" && test "$last" -gt 0; then
        echo "SEEN $last $square $total"
        continue
    fi
    test "$n" = "$((last + 1))" || exit 65
    if test "$version" = A; then
        square=$((square + 2 * n - 1))
        total=$((total + square))
    else
        square=$((n * n))
        total=$upcoming
        upcoming=$((total + (n + 1) * (n + 1)))
    fi
    if test "$n" = "$trigger" && test "$fault" = before; then exit 73; fi
    printf '%s %s %s %s %s %s\n' "$n" "$square" "$total" "$generation" "$$" "$version" >> effects
    last=$n
    if test "$n" = "$trigger" && test "$fault" = after; then exit 73; fi
    echo "NEW $last $square $total"
done
exit 66
