@echo off
setlocal EnableExtensions
cd /d "%~dp0"

rem HYDROGEN - Terraferma 1532
rem Apre il borgo pubblicato su GitHub Pages nel browser predefinito.
rem Cosi' ritrovi sempre lo stesso salvataggio (origine gmy77.github.io).
rem Per giocare in locale senza rete: start "" "%~dp0index.html?nuovo"

start "" "https://gmy77.github.io/hydrogen-terraferma/"
exit /b 0
