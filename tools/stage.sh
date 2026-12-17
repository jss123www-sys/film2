#!/usr/bin/env bash
# One command per pipeline stage (Levi 17.12: save tokens). Runs from anywhere; needs gh with access to jss123www-sys/film2.
#   stage.sh still   FILM 'JSON scenes' [k=v ...]           dispatch <film>-still, wait, fetch branch -> $OUT/<film>/still-<n>/ (contact.jpg + sNN.jpg)
#   stage.sh frames  FILM FROM TO [k=v ...]                 dispatch <film>-frames in shards of 10 (FROM..TO-1), wait, print run id
#   stage.sh compose FILM 'RUN IDS' BRANCH [k=v ...]         dispatch <film>-compose (later runs overwrite earlier frames), wait, fetch -> $OUT/<film>/<branch>/ + sheet
#   stage.sh wait    RUN_ID                                  poll a run until it completes, print the conclusion
# k=v pairs become workflow inputs (e.g. part=1 res=60 smp=16 dur=10 t0=34.5). OUT defaults to /mnt/project-files.
set -euo pipefail
REPO=jss123www-sys/film2; OUT=${OUT:-/mnt/project-files}; W=repos/$REPO/actions/workflows
inputs(){ for kv in "$@"; do printf -- "-f\ninputs[%s]=%s\n" "${kv%%=*}" "${kv#*=}"; done; }
dispatch(){ local wf=$1; shift; local before; before=$(gh api "$W/$wf/runs?per_page=1" -q '.workflow_runs[0].id // 0')
  mapfile -t A < <(inputs "$@"); gh api -X POST "$W/$wf/dispatches" -f ref="${REF:-main}" "${A[@]}" >/dev/null
  for i in $(seq 1 30); do sleep 4; local id; id=$(gh api "$W/$wf/runs?per_page=1" -q '.workflow_runs[0].id'); [ "$id" != "$before" ] && { echo "$id"; return; }; done; echo "no run started" >&2; exit 1; }
waitrun(){ while :; do local s; s=$(gh api repos/$REPO/actions/runs/$1 -q '.status+" "+(.conclusion // "")'); [[ $s == completed* ]] && { echo "$1 $s"; return; }; sleep 30; done; }
fetchb(){ local b=$1 dst=$2; local g=${GITDIR:-/home/claude/film2}; git -C "$g" fetch -q --depth 1 origin "+refs/heads/$b:refs/remotes/origin/$b"; mkdir -p "$dst"; git -C "$g" archive "origin/$b" | tar -x -C "$dst"; echo "$dst"; }
case $1 in
  still) F=$2 SC=$3; shift 3; id=$(dispatch "$F-still.yml" "scenes=$SC" "$@"); waitrun "$id"; n=$(gh api repos/$REPO/actions/runs/$id -q .run_number); fetchb "$F-still-$n" "$OUT/$F/still-$n";;
  frames) F=$2 A0=$3 A1=$4; shift 4; S=$(python3 -c "print(list(range($A0,$A1,10)))" | tr -d ' '); id=$(dispatch "$F-frames.yml" "starts=$S" "$@"); echo "run $id"; waitrun "$id";;
  compose) F=$2 RUNS=$3 B=$4; shift 4; id=$(dispatch "$F-compose.yml" "runs=$RUNS" "branch=$B" "$@"); waitrun "$id"; d=$(fetchb "$B" "$OUT/$F/$B"); f=$(ls "$d"/*.mp4 | head -1)
     ffmpeg -v error -y -i "$f" -vf "fps=1.2,scale=216:-1,tile=6x2" -frames:v 1 "$d/sheet-1s.jpg"; grep -E "frames|LOUD" "$d/log.txt" || true; echo "$f";;
  wait) waitrun "$2";;
  *) sed -n 2,8p "$0"; exit 1;;
esac
