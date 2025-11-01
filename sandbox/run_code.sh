#!/bin/bash
set -euo pipefail

# 1) cd into mounted project
cd /project

# 2) If project provides its own requirements.txt, install them
if [ -f requirements.txt ]; then
  echo "[sandbox] installing project requirements..."
  pip install --no-cache-dir -r requirements.txt
fi

# 3) Pick an entrypoint. Prefer ./run.sh, else main.py, else single *.py file
if [ -f run.sh ]; then
  echo "[sandbox] executing run.sh"
  chmod +x run.sh
  exec bash run.sh
elif [ -f main.py ]; then
  echo "[sandbox] executing main.py"
  exec python main.py
else
  # Fallback: run a single python file if only one exists
  pycount=$(ls -1 *.py 2>/dev/null | wc -l || true)
  if [ "$pycount" = "1" ]; then
    f=$(ls *.py)
    echo "[sandbox] executing $f"
    exec python "$f"
  fi
  echo "[sandbox] No entrypoint found. Provide run.sh or main.py"
  exit 64
fi
