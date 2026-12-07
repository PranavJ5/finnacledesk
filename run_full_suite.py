#!/usr/bin/env python
import subprocess
import sys

result = subprocess.run([sys.executable, '-m', 'pytest', 'tests', 'evals'], 
                       capture_output=True, text=True, cwd=r'c:\Users\hp\Workspaces\FinnacleDesk')
output = result.stdout + result.stderr
with open('full_suite_output.txt', 'w', encoding='utf-8') as f:
    f.write(output)
print(output[:2000])  # Print first 2000 chars
print(f"\n... (output saved to full_suite_output.txt, exit code: {result.returncode})")
sys.exit(result.returncode)
