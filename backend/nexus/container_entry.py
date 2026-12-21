"""Parser image entry point: supervise one child and emit one bounded JSON result."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

MAX_RESULT = 131072


def main():
    root = Path("/work")
    result = root / "result.json"
    config = json.loads(Path("/input/config.json").read_text(encoding="utf-8"))
    timeout = config.get("timeout_seconds")
    if type(timeout) is not int or not 5 <= timeout <= 60:
        print('{"error_code":"EXTRACTOR_RESULT_INVALID"}')
        return
    process = subprocess.Popen([sys.executable, "-m", "nexus.extract_worker",
        "/input/source.bin", "/input/config.json", str(result)], stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        print('{"error_code":"EXTRACTION_TIMEOUT"}')
        return
    if process.returncode or not result.is_file():
        print('{"error_code":"EXTRACTOR_RESOURCE_OR_PROCESS_FAILURE"}')
        return
    with result.open("rb") as source:
        raw = source.read(MAX_RESULT + 1)
    if not 1 <= len(raw) <= MAX_RESULT:
        print('{"error_code":"EXTRACTOR_RESULT_INVALID"}')
        return
    sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
