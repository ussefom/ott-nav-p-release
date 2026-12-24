#!/usr/bin/env python3
"""Validate a release APK and build the public stable channel document."""

import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

PACKAGES = {
    "legacy": ("studio.scillarium.ottnavigator", "stable.json"),
    "fork": ("ott.nav.p1771", "stable-fork.json"),
}
SIGNER = "a40da80a59d170caa950cf15c18c454d47a39b26989d8b640ecd745ba71bf5dc"
REPOSITORY = "ussefom/ott-nav-p-release"


def command(*args):
    result = subprocess.run(args, text=True, capture_output=True, check=True)
    return result.stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--channel", choices=PACKAGES, default="legacy")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--aapt", required=True)
    parser.add_argument("--apksigner", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    package, output_name = PACKAGES[args.channel]
    output = args.output or Path(output_name)
    if output.name != output_name:
        raise SystemExit("Output file does not match the selected channel")

    if not re.fullmatch(r"v[0-9][A-Za-z0-9._-]{0,80}", args.tag):
        raise SystemExit("Invalid release tag")
    if args.apk.name != "latest-patched.apk" or not args.apk.is_file():
        raise SystemExit("Expected latest-patched.apk")

    command(args.apksigner, "verify", "--verbose", str(args.apk))
    certificates = command(args.apksigner, "verify", "--print-certs", str(args.apk))
    match = re.search(r"Signer #1 certificate SHA-256 digest: ([0-9a-fA-F]{64})", certificates)
    if not match or match.group(1).lower() != SIGNER:
        raise SystemExit("Unexpected APK signing certificate")

    badging = command(args.aapt, "dump", "badging", str(args.apk))
    match = re.search(r"^package: name='([^']+)' versionCode='([0-9]+)' versionName='([^']+)'", badging, re.M)
    if not match or match.group(1) != package:
        raise SystemExit("Unexpected Android package")
    version_code = int(match.group(2))
    if version_code < 1:
        raise SystemExit("Invalid versionCode")
    version_name = match.group(3)

    digest = hashlib.sha256(args.apk.read_bytes()).hexdigest()
    if output.exists():
        previous = json.loads(output.read_text(encoding="utf-8"))
        old_code = int(previous["versionCode"])
        previous_is_test = str(previous.get("versionName", "")).lower().endswith("-test")
        new_is_test = version_name.lower().endswith("-test")
        if version_code < old_code:
            if not previous_is_test or new_is_test:
                raise SystemExit("Release does not advance the stable channel")
        elif version_code == old_code and digest != previous["apkSha256"]:
            raise SystemExit("Release does not advance the stable channel")

    metadata = {
        "schema": 1,
        "channel": "stable",
        "packageName": package,
        "versionName": version_name,
        "versionCode": version_code,
        "apkUrl": f"https://github.com/{REPOSITORY}/releases/download/{quote(args.tag, safe='')}/latest-patched.apk",
        "apkSha256": digest,
        "apkSize": args.apk.stat().st_size,
        "signerSha256": SIGNER,
        "publishedAt": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    }
    output.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
