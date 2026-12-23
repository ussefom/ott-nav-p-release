#!/usr/bin/env python3
"""Validate a release  APK and build the public stable channel docum ent."""

import argparse
import hashlib
impor t json
import re
import subprocess
from datet ime import datetime, timezone
from pathlib im port Path
from urllib.parse import quote

PAC KAGES = {
    "legacy": ("studio.scillarium.o ttnavigator", "stable.json"),
    "fork": ("i o.github.ussefom.ottnavpatched", "stable-fork .json"),
}
SIGNER = "a40da80a59d170caa950cf15 c18c454d47a39b26989d8b640ecd745ba71bf5dc"
REP OSITORY = "ussefom/ott-nav-p-release"


def c ommand(*args):
    result = subprocess.run(ar gs, text=True, capture_output=True, check=Tru e)
    return result.stdout


def main():
     parser = argparse.ArgumentParser()
    parse r.add_argument("--apk", type=Path, required=T rue)
    parser.add_argument("--channel", cho ices=PACKAGES, default="legacy")
    parser.a dd_argument("--tag", required=True)
    parse r.add_argument("--aapt", required=True)
    p arser.add_argument("--apksigner", required=Tr ue)
    parser.add_argument("--output", type= Path)
    args = parser.parse_args()
    pack age, output_name = PACKAGES[args.channel]
     output = args.output or Path(output_name)
     if output.name != output_name:
        rais e SystemExit("Output file does not match the  selected channel")

    if not re.fullmatch(r "v[0-9][A-Za-z0-9._-]{0,80}", args.tag):
         raise SystemExit("Invalid release tag")
     if args.apk.name != "latest-patched.apk" o r not args.apk.is_file():
        raise Syste mExit("Expected latest-patched.apk")

    com mand(args.apksigner, "verify", "--verbose", s tr(args.apk))
    certificates = command(args .apksigner, "verify", "--print-certs", str(ar gs.apk))
    match = re.search(r"Signer #1 ce rtificate SHA-256 digest: ([0-9a-fA-F]{64})",  certificates)
    if not match or match.grou p(1).lower() != SIGNER:
        raise SystemE xit("Unexpected APK signing certificate")

     badging = command(args.aapt, "dump", "badgi ng", str(args.apk))
    match = re.search(r"^ package: name='([^']+)' versionCode='([0-9]+) ' versionName='([^']+)'", badging, re.M)
     if not match or match.group(1) != package:
         raise SystemExit("Unexpected Android pa ckage")
    version_code = int(match.group(2) )
    if version_code < 1:
        raise Syst emExit("Invalid versionCode")
    version_nam e = match.group(3)

    digest = hashlib.sha2 56(args.apk.read_bytes()).hexdigest()
    if  output.exists():
        previous = json.load s(output.read_text(encoding="utf-8"))
         old_code = int(previous["versionCode"])
         if version_code < old_code or (version_co de == old_code and digest != previous["apkSha 256"]):
            raise SystemExit("Release  does not advance the stable channel")

    m etadata = {
        "schema": 1,
        "cha nnel": "stable",
        "packageName": packa ge,
        "versionName": version_name,
         "versionCode": version_code,
        "apk Url": f"https://github.com/{REPOSITORY}/relea ses/download/{quote(args.tag, safe='')}/lates t-patched.apk",
        "apkSha256": digest,
         "apkSize": args.apk.stat().st_size,
         "signerSha256": SIGNER,
        "publi shedAt": datetime.now(timezone.utc).isoformat (timespec="seconds").replace("+00:00", "Z"),
     }
    output.write_text(json.dumps(metada ta, indent=2, ensure_ascii=False) + "\n", enc oding="utf-8")
    print(json.dumps(metadata,  indent=2))


if __name__ == "__main__":
     main()
 