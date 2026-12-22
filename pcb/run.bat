@echo off
set PY="C:\Program Files\KiCad\10.0\bin\python.exe"
set CLI="C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
cd /d C:\prog\pcbtools\work
%PY% ..\mkpcb.py %1 . %2 || exit /b 1
%PY% ..\check.py %1_placed.kicad_pcb
set F=%1_placed.kicad_pcb
if not "%2"=="--noroute" set F=%1.kicad_pcb
%CLI% pcb export svg -o %1_top.svg --layers F.Cu,F.SilkS,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet %F% >nul
%CLI% pcb export svg -o %1_bot.svg --layers B.Cu,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet --mirror %F% >nul
%CLI% pcb export svg -o %1_asm.svg --layers F.Fab,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet %F% >nul
