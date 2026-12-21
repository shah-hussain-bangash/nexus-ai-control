"""Build harmless, explicitly reference-only scanner images on a disposable Docker runner."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time

MARKER = b"NXAVREFERENCEMARKERTEST20261221"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True)
    args = parser.parse_args()
    root = Path(args.directory).resolve()
    root.mkdir(parents=True, exist_ok=False)
    selected = {}
    for suffix, updated in (("reference", int(time.time())), ("stale", 0)):
        context = root / suffix
        definitions = context / "definitions"
        definitions.mkdir(parents=True)
        (definitions / "reference.ndb").write_text("Nexus.Reference.Marker:0:*:" + MARKER.hex() + "\n")
        (definitions / "nexus-definitions.json").write_text(json.dumps({
            "format":"nexus-clamav-definitions", "version":1,
            "profile":"synthetic_reference", "updated_at":updated}))
        (context / "Dockerfile").write_text(
            "FROM nexus-scanner-base-ci\nUSER 0\nCOPY --chmod=0444 definitions/* /var/lib/clamav/\nUSER 65532:65532\n")
        tag = "nexus-scanner-" + suffix + "-ci"
        subprocess.run(["docker", "build", "--quiet", "--tag", tag, str(context)], check=True)
        selected["NEXUS_TEST_SCANNER_IMAGE" if suffix == "reference" else "NEXUS_TEST_SCANNER_STALE_IMAGE"] = tag
    context = root / "stalled"
    context.mkdir()
    (context / "Dockerfile").write_text(
        'FROM nexus-scanner-base-ci\nENTRYPOINT ["python","-c","import time; time.sleep(120)"]\n')
    subprocess.run(["docker", "build", "--quiet", "--tag", "nexus-scanner-stalled-ci", str(context)], check=True)
    selected.update(NEXUS_TEST_SCANNER_EMPTY_IMAGE="nexus-scanner-base-ci",
                    NEXUS_TEST_SCANNER_STALLED_IMAGE="nexus-scanner-stalled-ci",
                    NEXUS_TEST_EXTRACTOR_IMAGE="nexus-extractor-ci")
    with Path(os.environ["GITHUB_ENV"]).open("a") as output:
        for name, tag in selected.items():
            image = subprocess.check_output(["docker", "image", "inspect", "--format={{.Id}}", tag], text=True).strip()
            output.write(name + "=" + image + "\n")


if __name__ == "__main__":
    main()
