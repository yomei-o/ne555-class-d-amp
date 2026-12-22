#!/bin/sh
# usage: sh all.sh BOARD   (route on the build machine, fetch, render, bundle)
set -e
B=$1; K=~/.claude/keys/ort_build_key; R=yomei@192.168.6.14
scp -q -i $K mkpcb.py boards.py check.py run.bat fab.bat $R:C:/prog/pcbtools/
ssh -i $K $R "C:\\prog\\pcbtools\\run.bat $B >nul & C:\\prog\\pcbtools\\fab.bat $B >nul & cd /d C:\\prog\\pcbtools\\work & \"C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe\" pcb drc -o ${B}_drc.txt $B.kicad_pcb >nul & type ${B}_drc.txt" | grep -E "^\[|Found" | sort | uniq -c
for f in ${B}_top.svg ${B}_bot.svg ${B}_asm.svg ${B}_wire_top.svg ${B}_wire_bot.svg; do scp -q -i $K "$R:C:/prog/pcbtools/work/$f" . ; done
rm -rf $B/fab; mkdir -p $B/fab
scp -q -i $K "$R:C:/prog/pcbtools/work/fab_$B/*" $B/fab/
scp -q -i $K "$R:C:/prog/pcbtools/work/$B.kicad_pcb" $B/
python render.py $B . >/dev/null && python wiring.py $B . >/dev/null
mv ${B}_preview.png ${B}_asm.png ${B}_wiring.png $B/
PYTHONIOENCODING=utf-8 python bundle.py $B
