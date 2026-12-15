#!/bin/sh
# Smoke check from the scaffold: replace it with the first real test.
[ -f README.md ] || { echo "smoke: README.md missing"; exit 1; }
