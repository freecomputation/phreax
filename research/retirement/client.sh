#!/bin/sh
# The same shell reads an unlinked input through descriptor 3 for the entire trial.
set -eu
test -f /lab/trinity-vm
test "$(id -u)" = 1000
echo "CLIENT $$ $(id -u)"
umask 077
cd /tmp
mkdir study
cd study
mkfifo ask reply

sample() {
    read -r now ignored < /proc/uptime
    read -r pages resident rest < /proc/$$/statm
    read -r key pos ignored < /proc/$$/fdinfo/3
    test "$key" = "pos:"
    read -r row < /proc/$$/stat
    set -- $row
    starttime=${22}
    childticks=$((${16} + ${17}))
    userticks=${14}
    systicks=${15}
    set -- /proc/$$/fd/*
    test ! -e input
    echo "MEASURE $expected $now $resident $# $pos $starttime $userticks $systicks $childticks"
}

start() {
    generation=$((generation + 1))
    fault=none
    if test "$generation" = 2; then fault=$fail; fi
    sh /lab/service.sh "$version" "$generation" "$fault" "$trigger" 3<&- < ask > reply &
    server=$!
    exec 4>ask 5<reply
    read -r ready <&5
    if test "$ready" != "READY $server $version $generation $expected $sq $sum"; then
        test "$1" = retry
        test "$ready" = "READY $server $version $generation $n $nextsq $nextsum"
    fi
    echo "$ready"
}

reap() {
    exec 4>&- 5<&-
    code=0
    wait "$server" || code=$?
    test "$code" = "$1"
    test ! -d "/proc/$server"
    echo "REAP $generation $server $code"
}

stop() {
    echo "END $expected" >&4
    read -r closed <&5
    test "$closed" = "CLOSED $server $expected"
    reap 0
}

swap() {
    stop
    if test "$version" = A && test "$name" != same; then version=B; else version=A; fi
    start clean
}

run() {
    name=$1
    length=$2
    interval=$3
    fail=$4
    trigger=$5
    generation=0
    version=A
    expected=0
    sq=0
    sum=0
    : > effects
    i=1
    while test "$i" -le "$length"; do
        echo "$i"
        i=$((i + 1))
    done > input
    exec 3<input
    rm input
    test "$(readlink /proc/$$/fd/3)" = "/tmp/study/input (deleted)"
    test ! -e input
    echo "BEGIN $name $$ $length $interval $fail $trigger"
    start clean
    sample
    while read -r n <&3; do
        test "$n" = "$((expected + 1))"
        if test "$interval" -gt 0 && test "$expected" -gt 0 && test "$((expected % interval))" = 0; then
            swap
        fi
        nextsq=$((n * n))
        nextsum=$((n * (n + 1) * (2 * n + 1) / 6))
        echo "ADD $n" >&4
        if ! read -r got <&5; then
            # Either failure has the same status. Repeat exactly the same request once.
            reap 73
            version=A
            start retry
            echo "ADD $n" >&4
            read -r got <&5
            case "$got" in
                "SEEN $n $nextsq $nextsum"|"NEW $n $nextsq $nextsum") ;;
                *) exit 72 ;;
            esac
        else
            test "$got" = "NEW $n $nextsq $nextsum"
        fi
        expected=$n
        sq=$nextsq
        sum=$nextsum
        read -r stamp ignored < /proc/uptime
        echo "ACK $got $server $generation $$ $stamp"
        if test "$((n % 100))" = 0 || test "$n" = 24 || test "$n" = 25; then sample; fi
    done
    test "$expected" = "$length"
    test ! -e input
    sample
    stop
    test "$(readlink /proc/$$/fd/3)" = "/tmp/study/input (deleted)"
    exec 3<&-
    read -r stamp ignored < /proc/uptime
    echo "DONE $name $$ $stamp"
    sha256sum effects
}

while read -r line; do
    set -- $line
    test "$#" = 5
    run "$@"
done < /lab/cases
echo "FINISH $$"
