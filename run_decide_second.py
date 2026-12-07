import subprocess
import sys

# Read the link from file
with open("test_link.txt", "r") as f:
    link = f.read().strip()

# Test the decide command a second time
result = subprocess.run(["uv", "run", "approvals.py", "decide", link], 
                        capture_output=True, text=True, timeout=30)
with open("decide_second_result.txt", "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")
print("Second decide complete")
