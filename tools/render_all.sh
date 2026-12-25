#!/bin/sh
# Every sheet and scene of a stage, two at a time so that the machine stays usable. Usage: sh tools/render_all.sh [samples]
cd "$(dirname "$0")/.." || exit 1
N=${1:-56}
{ for o in sofa table bookshelf casement stair_straight fence_picket floor_lamp; do echo "sizes $o $N"; done
  echo "normal $N"
  for s in room facade lot street; do for m in day night; do echo "scene $s $m $N"; done; done; } | xargs -P 2 -L 1 node tools/sheets.mjs
