@echo off
cd c:\Users\hp\Workspaces\FinnacleDesk
uv run pytest > all_tests.txt 2>&1
type all_tests.txt
