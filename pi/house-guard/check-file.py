"""Ask docket-owner whether a file tool may write this destination. The text is never read."""
import json
from pathlib import Path
import runpy
import subprocess
import sys


file_write = runpy.run_path(sys.argv[1])["file_write"]
request = json.load(sys.stdin)
try:
    file_write(Path(request["path"]), Path(request["cwd"]))
except (KeyError, ValueError, TypeError, RuntimeError, OSError, subprocess.SubprocessError):
    sys.exit("Docket: ask the owner through a docket question.")
print("allow")
