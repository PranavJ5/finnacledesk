import subprocess
import sys

# Read the link from file
with open("test_link.txt", "r") as f:
    link = f.read().strip()

# Test the decide command twice
print("First decide command:")
result1 = subprocess.run(["uv", "run", "approvals.py", "decide", link], 
                        capture_output=True, text=True, timeout=30)
print("STDOUT:", result1.stdout)
print("STDERR:", result1.stderr)
print("Return code:", result1.returncode)

print("\n" + "="*60 + "\n")
print("Second decide command (should say 'already recorded'):")
result2 = subprocess.run(["uv", "run", "approvals.py", "decide", link], 
                        capture_output=True, text=True, timeout=30)
print("STDOUT:", result2.stdout)
print("STDERR:", result2.stderr)
print("Return code:", result2.returncode)
