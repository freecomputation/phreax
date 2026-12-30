#!/bin/bash
# Runs under the private build initramfs in the offline guest only.
set -euo pipefail
test "$(id -u)" = 0
test "$(cat /sys/block/vda/serial)" = trinity-workspace
test "$(cat /sys/block/vdc/serial)" = trinity-medium
test "$(cat /sys/block/vdc/ro)" = 1
test "$(cat /usr/sbin/policy-rc.d)" = "exit 101"
test -x /usr/sbin/policy-rc.d
test -f /mnt/live.sha256
test ! -d /var/lib/security-guardian
# An earlier installation must not contribute enrolled state either.
test ! -d /var/lib/noqed
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
cd /mnt
sha256sum --check --quiet --strict live.sha256
test "$(find pkgs -type f -name '*.deb' | wc -l)" = "$(wc -l <live.sha256)"
test -z "$(find pkgs ! -type f ! -type d -print -quit)"
if test -e /media/prepared; then
    sha256sum --check --quiet --strict /media/prepared
    exit 0
fi
echo "Verified the live package set"
mkdir -p /tmp/empty-sources
touch /tmp/empty-sources/trinity.list
apt=(apt-get -o Dir::Etc::sourcelist=/tmp/empty-sources/trinity.list
     -o Dir::Etc::sourceparts=/tmp/empty-sources -o Acquire::Retries=0
     --no-install-recommends)
if test -e /media/updates.log; then
    echo 'Checking the interrupted desktop transaction'
    dpkg --configure -a >"/media/configure-$(date +%s).log" 2>&1 ||
        echo 'Some packages still need the remaining archives'
fi
"${apt[@]}" -s install /mnt/pkgs/*.deb >/media/transaction.log
# No unrelated removals, including when resuming after the ABI transition.
case "$(awk '/^Remv /{print $2}' /media/transaction.log)" in
    libusbredirparser1) grep -q '^Inst libusbredirparser1t64 ' /media/transaction.log ;;
    '') test -e /media/updates.log ;;
    *) exit 1 ;;
esac
grep ' upgraded, .* newly installed' /media/transaction.log
"${apt[@]}" -y install /mnt/pkgs/*.deb 2>&1 |
    tee -a /media/updates.log |
    awk '/^(Unpacking|Setting up) / && ++steps % 100 == 0 {print steps,$1,$2; fflush()}' ||
    { tail -40 /media/updates.log; exit 1; }
test -z "$(dpkg --audit)"
"${apt[@]}" check
test -s /boot/vmlinuz-6.8.0-155-generic
test -d /lib/modules/6.8.0-155-generic
# The control ISO has moved the older kernel out of the root filesystem.
# Retire just that superseded ABI, without autoremove or touching the metapackages.
old=(linux-headers-6.8.0-107 linux-headers-6.8.0-107-generic
     linux-image-6.8.0-107-generic linux-modules-6.8.0-107-generic
     linux-modules-extra-6.8.0-107-generic)
"${apt[@]}" -s purge "${old[@]}" >/media/retire.log
printf '%s\n' "${old[@]}" | sort >/tmp/allowed
awk '/^(Purg|Remv) /{print $2}' /media/retire.log | sort >/tmp/proposed
comm -13 /tmp/allowed /tmp/proposed >/tmp/other
test ! -s /tmp/other
"${apt[@]}" -y purge "${old[@]}" >/media/purge.log 2>&1 ||
    { tail -25 /media/purge.log; exit 1; }
test -z "$(dpkg --audit)"
"${apt[@]}" check
for package in "${old[@]}"; do
    if dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null | grep -q '^installed$'; then
        exit 1
    fi
done
dpkg-query -W linux-generic linux-image-generic linux-headers-generic
sha256sum live.sha256 > /media/prepared
echo "Prepared updated GNU/Linux base"
