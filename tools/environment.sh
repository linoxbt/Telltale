#!/bin/bash
# Proof P10: the exact environment the evidence was made in. Writes evidence/proofs/environment.txt
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p evidence/proofs
{
  echo '$ uname -a'; uname -a
  echo; echo '$ python --version'; python --version
  echo; echo '$ pip freeze'; pip freeze
  echo; echo '$ qemu-system-x86_64 --version'; qemu-system-x86_64 --version
  echo; echo '$ dotnet --version'; dotnet --version
  echo; echo '$ zstd --version'; zstd --version
  echo; echo '$ ls /dev/kvm'; ls /dev/kvm 2>&1 || true
  echo; echo '$ nproc'; nproc
  echo; echo '$ sha256sum symbols/linux/*'; sha256sum symbols/linux/*
  echo; echo "Lab guest: Ubuntu 24.04 cloud image release 20261017 (lab/run.sh), kernel banner:"
  grep -m1 -a -o 'Linux version [^(]*' lab/build/clean/serial.log 2>/dev/null || echo "(no lab build here)"
} > evidence/proofs/environment.txt
echo "wrote evidence/proofs/environment.txt"
