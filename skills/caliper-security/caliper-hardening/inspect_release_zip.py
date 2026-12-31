#!/usr/bin/env python3
"""Record digest-bound, read-only inventory evidence for a release ZIP."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zipfile


INSPECTOR_VERSION = "1"
MAX_BYTES = 128 * 1024 * 1024
NESTED_SUFFIXES = {".zip", ".jar", ".apk", ".whl", ".tgz", ".gz", ".tar", ".7z", ".rar", ".pack",
                   ".asar", ".nupkg"}
REVIEW_SUFFIXES = {".map", ".pdb", ".dwarf", ".debug"}
SENSITIVE_SUFFIXES = {".pem", ".key"}
SENSITIVE_NAMES = {"id_rsa", "id_ed25519"}
ENV_ALLOWLIST = {".env.example", ".env.sample", ".env.template"}


def member_path(name):
    return PurePosixPath(name.replace("\\", "/"))


def inspect(path):
    with path.open("rb") as artifact:
        before = os.fstat(artifact.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_BYTES:
            raise ValueError("Expected a regular release ZIP of at most 128 MiB.")
        digest = hashlib.file_digest(artifact, "sha256").hexdigest()
        with zipfile.ZipFile(artifact) as archive:
            members = sorted(info.filename for info in archive.infolist() if not info.is_dir())
        after = os.fstat(artifact.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns
        ):
            raise ValueError("Artifact changed during inspection.")
    findings = []
    uncovered = []
    for name in members:
        member = member_path(name)
        suffix = member.suffix.lower()
        base = member.name.lower()
        if suffix in REVIEW_SUFFIXES or any(part.lower().endswith(".dsym") for part in member.parts):
            findings.append({"member": name, "reason": "possible source map or debugging artifact"})
        elif (
            base in SENSITIVE_NAMES
            or suffix in SENSITIVE_SUFFIXES
            or ((base == ".env" or base.startswith(".env.")) and base not in ENV_ALLOWLIST)
        ):
            findings.append({"member": name, "reason": "possible credential or environment file"})
        if suffix in NESTED_SUFFIXES:
            uncovered.append({"member": name, "reason": "nested contents were not inspected"})
    return {
        "artifact": path.name,
        "digest": "sha256:" + digest,
        "inspector": {"name": "caliper-release-zip", "version": INSPECTOR_VERSION},
        "member_names": members,
        "findings": findings,
        "nested_coverage_gaps": uncovered,
        "coverage": {"member_names": True, "member_contents": False, "runtime": False},
        "status": "review" if findings or uncovered else "inventoried",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        if not args.archive.is_file():
            raise ValueError("Expected a regular ZIP file.")
        report = inspect(args.archive)
    except (OSError, ValueError, zipfile.BadZipFile, NotImplementedError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return int(report["status"] == "review")


if __name__ == "__main__":
    raise SystemExit(main())
