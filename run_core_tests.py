import subprocess
import sys

# Run only the core module tests that don't require langsmith/mcp/google
result = subprocess.run([sys.executable, "-m", "pytest", "tests/test_module4.py", "tests/test_module5.py", "-v"], 
                       capture_output=True, text=True, timeout=120)
with open("core_tests_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("Core tests complete")
