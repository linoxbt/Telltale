#!/bin/bash
# usage: lab/run.sh SCENARIO     one of: clean running exited-python exited-dotnet pressure debugger
# Boots a throwaway Ubuntu VM, runs the scenario and saves each capture to samples/<name>.elf
# TAG=b2 lab/run.sh SCENARIO     saves under <name>-b2, so repeat boots do not overwrite each other
set -euo pipefail
cd "$(dirname "$0")/.."
scenario=$1; work=lab/build/$scenario${TAG:+-$TAG}  # tagged boots can run side by side
release=https://cloud-images.ubuntu.com/releases/noble/release-20261017
release=$release/ubuntu-24.04-server-cloudimg-amd64.img
mkdir -p "$work/seed" samples lab/build
[ -f lab/build/noble.img ] || curl -fL -o lab/build/noble.img "$release"
[ -f lab/build/worker/Worker.dll ] || dotnet publish lab/worker -c Release -o lab/build/worker
root=$(dirname "$(readlink -f "$(command -v dotnet)")"); s=$work/seed
mkdir -p "$s/dotnet/host/fxr" "$s/dotnet/shared/Microsoft.NETCore.App"
cp -L "$root/dotnet" "$s/dotnet/"
cp -rL "$root"/host/fxr/8.* "$s/dotnet/host/fxr/"
cp -rL "$root"/shared/Microsoft.NETCore.App/8.* "$s/dotnet/shared/Microsoft.NETCore.App/"
cp -r lab/build/worker "$s/"; cp lab/*.py lab/stage.sh "$s/"; echo "$scenario" > "$s/scenario"
net="none"; printf 'version: 2\nethernets: {}\n' > "$s/network-config"
if [ "$scenario" = debugger ]; then  # gdb comes from host packages: no VM ever gets a network
  mkdir -p lab/build/debs && cd lab/build/debs
  ls gdb_*.deb > /dev/null 2>&1 || apt-get download $(apt-cache depends --recurse --no-recommends \
    --no-suggests --no-conflicts --no-breaks --no-replaces --no-enhances gdb | grep -E '^\w' | sort -u)
  cd - > /dev/null && cp -r lab/build/debs "$s/"
fi
echo "instance-id: $scenario" > "$s/meta-data"
cat > "$s/user-data" <<'Y'
#cloud-config
password: lab
chpasswd: {expire: false}
package_update: false
runcmd:
- mkdir -p /mnt/c && mount /dev/disk/by-label/cidata /mnt/c
- cp -r /mnt/c /opt/lab && chmod -R a+rx /opt/lab
- systemd-run --unit=stage bash /opt/lab/stage.sh
Y
genisoimage -quiet -output "$work/seed.iso" -volid cidata -joliet -joliet-long -rock "$s"
rm -f "$work/disk.qcow2" "$work/serial.log" "$work/mon.sock"
qemu-img create -q -f qcow2 -b "$PWD/lab/build/noble.img" -F qcow2 "$work/disk.qcow2"
# la57=off: Volatility 3 2.28.2 listed no processes from a guest using 5-level paging
# smap=off: without KVM, .NET crashes in the guest after a few minutes when SMAP is on
qemu-system-x86_64 -accel kvm -accel tcg,thread=multi -cpu max,la57=off,smap=off -smp 2 -m 1024 \
  -drive file="$work/disk.qcow2",if=virtio -drive file="$work/seed.iso",media=cdrom \
  -nic "$net" -display none \
  -serial file:"$work/serial.log" -monitor unix:"$work/mon.sock",server,nowait &
vm=$!; trap 'kill $vm 2>/dev/null || true' EXIT
done=" "
while kill -0 $vm 2>/dev/null; do
  sleep 3
  for name in $(tr -d '\r' < "$work/serial.log" 2>/dev/null | sed -n 's/^LAB-SNAP //p'); do
    case "$done" in *" $name "*) continue ;; esac
    label=$name${TAG:+-$TAG}; out=$PWD/samples/$label.elf; rm -f "$out"
    { echo stop; sleep 1; echo "dump-guest-memory $out"; sleep 30; echo cont; sleep 1; } \
      | socat - UNIX-CONNECT:"$work/mon.sock" > /dev/null
    done="$done$name "; mkdir -p "evidence/$label"
    tr -d '\r' < "$work/serial.log" | grep -aE '^LAB-(TRUTH|PS)' \
      > "evidence/$label/truth.txt" || true
    echo "captured $label $(stat -c %s "$out") bytes"
    [ "${2:-}" != "$name" ] || exit 0
  done
  tr -d '\r' < "$work/serial.log" 2>/dev/null | grep -q '^LAB-DONE' && exit 0
done
