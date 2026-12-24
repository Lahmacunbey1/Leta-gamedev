#!/bin/bash
# Films a Godot scene at a fixed frame rate, with sound. Never touches the player's save (separate home folder).
#   film.sh OUTPUT.avi WIDTH HEIGHT FPS TIME_LIMIT [options passed to the game...]
# Variables: GODOT (default: godot), PROJECT (default: current folder), DRIVER (default: opengl3)
set -u
[ $# -lt 5 ] && { sed -n 2,4p "$0"; exit 2; }
OUT=$(realpath -m "$1"); WIDTH=$2; HEIGHT=$3; FPS=$4; LIMIT=$5; shift 5
PROJECT=${PROJECT:-$PWD}; GODOT=${GODOT:-godot}; HOME_DIR=$(mktemp -d "${TMPDIR:-/tmp}/film_XXXXXX"); LOG=$HOME_DIR/log.txt
SCREEN=(); [ -z "${DISPLAY:-}" ] && command -v xvfb-run > /dev/null && SCREEN=(xvfb-run -a -s "-screen 0 ${WIDTH}x${HEIGHT}x24")
HOME=$HOME_DIR timeout "$LIMIT" "${SCREEN[@]}" "$GODOT" --path "$PROJECT" --rendering-driver "${DRIVER:-opengl3}" --write-movie "$OUT" --fixed-fps "$FPS" --resolution "${WIDTH}x${HEIGHT}" -- "$@" > "$LOG" 2>&1
CODE=$?
grep -iE "script error|parse error|shader error|at: .*\.gd" "$LOG" | sort | uniq -c | head -12
[ -s "$OUT" ] && echo "film: $OUT ($(du -h "$OUT" | cut -f1)), code $CODE, log: $LOG" || { echo "no film produced, log: $LOG"; tail -5 "$LOG"; exit 1; }
