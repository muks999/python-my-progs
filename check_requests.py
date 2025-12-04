import sys
import subprocess
import shutil

def check_requests(python_version):
    try:
        result = subprocess.run(
            [python_version, '-c', "import requests; print(f'✓ {sys.executable} - requests {requests.__version__}')"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(result.stdout.strip())
        else:
            print(f"✗ {python_version} - NO requests")
    except FileNotFoundError:
        print(f"✗ {python_version} - NOT FOUND")

python_versions = [
    "python3",
    "/usr/bin/python3",
    "/usr/bin/python",
    "python3.11",
    "python3.12"
]
# Проверьте все найденные Python
for python in python_versions:
    if shutil.which(python):
        check_requests(python)
    else:
        print(f"✗ {python} - NOT FOUND")