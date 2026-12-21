"""Single-source ClamAV entry point; no network or application imports."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import zipfile

MAX_AGE = 86400
DB = Path("/var/lib/clamav")


def error(code):
    print(json.dumps({"error_code": code}))


def unique(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError()
        value[key] = item
    return value


def zip_policy(source):
    """Reject bounded ZIP-container policy violations without unpacking members."""
    if not zipfile.is_zipfile(source):
        return True
    try:
        with zipfile.ZipFile(source) as archive:
            entries = archive.infolist()
            if len(entries) > 200:
                return False
            total = 0
            for item in entries:
                total += item.file_size
                if (item.flag_bits & 1 or item.file_size > 2 * 1024 * 1024 or
                        total > 16 * 1024 * 1024 or
                        item.file_size > 100 * max(1, item.compress_size)):
                    return False
        return True
    except (OSError, ValueError, zipfile.BadZipFile):
        return False


def main():
    source = Path("/input/source.bin")
    try:
        with source.open("rb") as stream:
            raw = stream.read(1048577)
        if not 1 <= len(raw) <= 1048576:
            return error("MALWARE_SCAN_RESULT_INVALID")
        if not zip_policy(source):
            return error("MALWARE_SCAN_BLOCKED")
        with (DB / "nexus-definitions.json").open("rb") as stream:
            manifest_raw = stream.read(4097)
        if len(manifest_raw) > 4096:
            raise ValueError()
        manifest = json.loads(manifest_raw, object_pairs_hook=unique)
        if type(manifest) is not dict or set(manifest) != {"format", "version", "profile", "updated_at"}:
            raise ValueError()
        if manifest["format"] != "nexus-clamav-definitions" or type(manifest["version"]) is not int or manifest["version"] != 1:
            raise ValueError()
        profile, updated = manifest["profile"], manifest["updated_at"]
        now = int(time.time())
        if type(updated) is not int or not 0 <= now - updated <= MAX_AGE:
            return error("MALWARE_DEFINITIONS_STALE")
        entries = []
        for path in DB.iterdir():
            if len(entries) >= 16:
                raise ValueError()
            entries.append(path)
        names = {path.name for path in entries}
        if any(not path.is_file() or path.is_symlink() for path in entries):
            raise ValueError()
        extra = []
        if profile == "synthetic_reference":
            if names != {"nexus-definitions.json", "reference.ndb"}:
                raise ValueError()
        elif profile == "operator_managed":
            databases = {"main.cvd", "main.cld", "daily.cvd", "daily.cld", "bytecode.cvd", "bytecode.cld"}
            allowed = {"nexus-definitions.json", *databases, *(name + ".sign" for name in databases)}
            if (not names <= allowed or len(names & {"main.cvd", "main.cld"}) != 1 or
                    len(names & {"daily.cvd", "daily.cld"}) != 1 or
                    len(names & {"bytecode.cvd", "bytecode.cld"}) > 1):
                raise ValueError()
            extra = ["--official-db-only=yes", "--fail-if-cvd-older-than=1"]
        else:
            return error("MALWARE_DATABASE_NOT_ACCEPTED")
        config = json.loads(Path("/input/config.json").read_text(encoding="utf-8"))
        timeout = config.get("timeout_seconds")
        if type(timeout) is not int or not 5 <= timeout <= 60:
            raise ValueError()
        command = ["clamscan", "--database=/var/lib/clamav", "--no-summary",
            "--alert-exceeds-max=yes", "--alert-encrypted=yes", "--alert-macros=yes",
            "--max-filesize=2M", "--max-scansize=16M", "--max-files=200",
            "--max-recursion=8", *extra, str(source)]
        try:
            result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return error("MALWARE_SCAN_TIMEOUT")
        if result.returncode == 1:
            return error("MALWARE_SCAN_BLOCKED")
        if result.returncode != 0:
            return error("MALWARE_SCAN_UNAVAILABLE")
        print(json.dumps({"status":"clear", "engine":"clamav",
            "source_sha256":hashlib.sha256(raw).hexdigest(), "database_profile":profile,
            "definitions_updated_at":updated, "scanned_at":int(time.time())}))
    except Exception:
        error("MALWARE_SCAN_UNAVAILABLE")


if __name__ == "__main__":
    main()
