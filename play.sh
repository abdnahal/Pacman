#!/bin/sh
# Always resolve the editable config and score file beside the game.
set -eu
cd -- "$(dirname -- "$0")"
exec ./pacman config.json
