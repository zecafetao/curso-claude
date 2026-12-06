@echo off
rem Gera o rascunho do relatorio mensal no dia 2 de cada mes. Material do projeto final do Nivel 5.
rem Coloque na pasta dos scripts, ao lado do .venv. As exportacoes do mes e do anterior vao em entrada_crm.
rem Agendar: schtasks /Create /TN "Relatorio mensal" /TR "C:\caminho\relatorio_mensal_agendado.bat" /SC MONTHLY /D 2 /ST 07:47
chcp 65001 > nul
set PYTHONUTF8=1
cd /d "%~dp0"
if not exist logs mkdir logs
echo ==== %date% %time% >> logs\relatorio_agendado.log
".venv\Scripts\python.exe" relatorio_agendado.py entrada_crm rascunhos >> logs\relatorio_agendado.log 2>&1
