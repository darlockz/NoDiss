#!/bin/bash
cd "$1" || exit 1
for f in *; do n="$f"; case "${n,,}" in *.jpeg) n="${n%.*}.jpg";; esac; n="${n// /_}"; [ "$n" != "$f" ] && mv -- "$f" "$n"; done
