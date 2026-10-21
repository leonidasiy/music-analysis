"""Extract only the fixed, individually CC BY 4.0 OpenMIC pilot; no network or inference."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def prepare(manifest):
    data = json.loads(manifest.read_text())
    archive = manifest.parent / data["archive"]["path"]
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != data["archive"]["sha256"]:
            raise ValueError("OpenMIC archive checksum mismatch")
    remaining = {case["archive_member"]: case for case in data["cases"]}
    if len(remaining) != len(data["cases"]):
        raise ValueError("Duplicate audio members")
    with tarfile.open(archive, "r:gz") as source:
        for member in source:
            case = remaining.get(member.name)
            if case is None:
                continue
            if case["metadata"]["license_url"] != "http://creativecommons.org/licenses/by/4.0/":
                raise ValueError(f"Recording license outside pilot: {case['id']}")
            if not member.isfile():
                raise ValueError(f"Not a regular audio file: {member.name}")
            with source.extractfile(member) as stream:
                content = stream.read()
            if hashlib.sha256(content).hexdigest() != case["sha256"]:
                raise ValueError(f"Audio checksum mismatch: {case['id']}")
            destination = manifest.parent / case["audio"]
            if destination.exists():
                if destination.read_bytes() != content:
                    raise ValueError(f"Refusing to overwrite changed audio: {case['id']}")
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    try:
                        stream.write(content)
                    except BaseException:
                        destination.unlink()
                        raise
            del remaining[member.name]
    if remaining:
        raise ValueError(f"Missing audio members: {sorted(remaining)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("openmic-pilot.json"))
    args = parser.parse_args()
    prepare(args.manifest)
    print("Prepared fixed OpenMIC pilot; no network or inference used")
