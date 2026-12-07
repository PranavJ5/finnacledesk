import subprocess
import sys

result = subprocess.run(["uv", "run", "check.py"], 
                       capture_output=True, text=True, timeout=60)
with open("check_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("Check complete")
