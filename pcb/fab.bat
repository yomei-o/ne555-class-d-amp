@echo off
set CLI="C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
cd /d C:\prog\pcbtools\work
if exist fab_%1 rmdir /s /q fab_%1
mkdir fab_%1
%CLI% pcb export gerbers -o fab_%1 -l F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --check-zones %1.kicad_pcb >nul
%CLI% pcb export drill -o fab_%1\ --format excellon -u mm --generate-map --map-format pdf %1.kicad_pcb >nul
%CLI% pcb export svg -o %1_wire_top.svg --layers F.Cu,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet %1_traces.kicad_pcb >nul
%CLI% pcb export svg -o %1_wire_bot.svg --layers B.Cu,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet %1_traces.kicad_pcb >nul
%CLI% pcb export pdf -o %1_layers.pdf --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts --mode-multipage --exclude-drawing-sheet %1.kicad_pcb >nul
dir /b fab_%1
