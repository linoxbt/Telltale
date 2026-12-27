#!/bin/bash
# Runs inside the VM. Prints LAB-SNAP <name> when the host should capture memory.
say() { echo "LAB-$*" > /dev/ttyS0; }
snap() { say SNAP "$1"; sleep 45; }
L=/opt/lab
systemd-run --unit=worker --setenv=DOTNET_GCHeapHardLimit=0x8000000 \
  $L/dotnet/dotnet $L/worker/Worker.dll
systemd-run --unit=service python3 $L/service.py
systemd-run --unit=bystander python3 $L/bystander.py
sleep 90
ps -eo pid,comm,args | grep "$L/" | grep -v grep | sed 's/^/LAB-PS /' > /dev/ttyS0
case "$(cat $L/scenario)" in
  clean) snap clean ;;
  running) systemd-run --unit=copier python3 $L/copier.py stay service.py; sleep 60; snap running ;;
  exited-python)
    python3 $L/copier.py exit service.py; sleep 60; snap exited-python-1m
    sleep 450; snap exited-python-10m ;;
  exited-dotnet)
    snap before
    python3 $L/copier.py exit Worker.dll; sleep 60; snap exited-dotnet-1m
    sleep 450; snap exited-dotnet-10m
    sleep 2900; snap exited-dotnet-60m ;;
  pressure) python3 $L/copier.py exit Worker.dll; python3 $L/churn.py; sleep 20; snap pressure ;;
  debugger) apt-get update -q && apt-get install -y -q gdb
    gcore -o /tmp/core "$(pgrep -f $L/worker/Worker.dll | head -1)"; sleep 60; snap debugger ;;
esac
say DONE
