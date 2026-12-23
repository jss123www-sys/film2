#!/bin/bash
F=$1; cd /home/user/film2/manhole
[ -f fr_s/f$(printf %05d $F).png ] && exit 0
SAMPLE=1 F=$F RES=50 SMP=16 OUT=fr_s/f$(printf %05d $F).png HLIB=/home/user/film2-out GRASSN=30000 python3 film.py >t/fr$F.log 2>&1
