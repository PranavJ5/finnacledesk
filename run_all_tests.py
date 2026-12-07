import subprocess
import sys

result = subprocess.run([sys.executable, "-m", "pytest"], 
                       capture_output=True, text=True, timeout=120)
with open("all_tests_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("All tests complete")
