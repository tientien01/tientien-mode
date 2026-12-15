#!/bin/sh
# Done command: every check the project needs, in one place.
set -e
sh tests/smoke.sh
echo "check: ok"
