#!/usr/bin/env python
import subprocess
import sys
import os

os.environ['MODEL_MODE'] = 'replay'
result = subprocess.run([sys.executable, '-m', 'pytest', 'evals'], 
                       capture_output=True, text=True, cwd=r'c:\Users\hp\Workspaces\FinnacleDesk')
print(result.stdout)
print(result.stderr)
sys.exit(result.returncode)
