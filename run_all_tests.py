#!/usr/bin/env python
import subprocess
import sys

result = subprocess.run([sys.executable, '-m', 'pytest'], 
                       capture_output=True, text=True, cwd=r'c:\Users\hp\Workspaces\FinnacleDesk')
output = result.stdout + result.stderr
with open('all_tests_output.txt', 'w', encoding='utf-8') as f:
    f.write(output)
print(output)
sys.exit(result.returncode)
