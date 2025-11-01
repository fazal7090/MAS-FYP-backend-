import os
import shlex
import subprocess
import uuid
from pathlib import Path

# Windows tip: docker CLI accepts normal absolute paths via Python (no WSL path tricks needed)

def run_in_sandbox(project_dir: str, timeout_sec: int = 120):
    """
    Run uploaded project inside the mas-sandbox image.
    - project_dir: absolute path to the extracted upload
    - returns (exit_code, stdout, stderr)
    """
    project_dir = str(Path(project_dir).resolve())
    print(project_dir)

    # Build docker run command
    cmd = [
        "docker", "run",
        "--rm",                    # delete container after it exits
        "--network", "none",       # no outbound network (safer)
        "--pids-limit", "256",     # basic safety limits
        "--memory", "1g",
        "--cpus", "1.0",
        "-v", f"{project_dir}:/project:ro",   # mount project read-only
        "-w", "/project",
        "mas-sandbox3:latest",
        "bash", "-lc", "/usr/local/bin/run_code.sh"
    ]

    # If you want logs in real time, avoid check=True and capture_output=True;
    # here we capture them to return to your API caller.
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        stdout, stderr = proc.communicate(timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        proc.kill()
        return (124, "", "Sandbox timeout")

    return (proc.returncode, stdout, stderr)
