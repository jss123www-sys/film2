#!/bin/bash
cd /home/user/film2/manhole
F=$1; O=prev/p$(printf %05d $F).png
[ -f $O ] || S2=1 F=$F RES=19 SMP=4 OUT=$O HLIB=/home/user/film2-out GRASSN=4000 python3 film.py >/dev/null 2>&1
