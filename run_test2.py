import subprocess
import sys

result = subprocess.run([sys.executable, "-m", "pytest", "tests/test_module5.py", "-v"], 
                       capture_output=True, text=True, timeout=60)
with open("test_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("Test complete, results written to test_result.txt")
