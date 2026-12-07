import subprocess
import sys

result = subprocess.run(["uv", "run", "approvals.py", "list"], 
                       capture_output=True, text=True, timeout=30)
with open("approvals_list_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("Approvals list complete")
