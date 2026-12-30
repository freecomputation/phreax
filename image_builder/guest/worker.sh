#!/bin/sh
# Fixed-purpose, stateless serial worker. The supervisor allows one request at a time.
set -eu
set -o pipefail
export LC_ALL=C PATH=/bin:/usr/bin:/usr/sbin:/sbin
case "$1:$(uname -s)" in
    hurd:GNU|system-kernel:Linux|linux:Linux) ;;
    *) exit 1 ;;
esac
printf 'TR1 READY %s\n' "$1"
while IFS=' ' read -r magic action number operation data extra; do
    test "$magic" = TR1 && test "$action" = ASK || continue
    case "$number" in ''|*[!0-9]*) continue ;; esac
    case "$data" in ''|*[!a-zA-Z0-9+/=]*) continue ;; esac
    test "${#data}" -le 128 && test "${#number}" -le 9 && test -z "$extra" || continue
    case "$operation" in
        digest)
            answer=$(printf %s "$data" | base64 -d | sha256sum)
            answer=${answer%% *} ;;
        upper)
            answer=$(printf %s "$data" | base64 -d | tr 'a-z' 'A-Z' | base64 -w 0) ;;
        words)
            answer=$(printf %s "$data" | base64 -d | tr -c ' \011\012\013\014\015' x | wc -w)
            answer=$((answer + 0)) ;;
        *) continue ;;
    esac
    printf 'TR1 OK %s %s\n' "$number" "$answer"
done
