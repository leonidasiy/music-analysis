"""Extract the fixed GuitarSet pilot from locally downloaded, checksum-pinned ZIPs."""
import hashlib
import json
from pathlib import Path
import zipfile


def prepare(manifest):
    data = json.loads(manifest.read_text())
    archives = data["archives"]
    # Check every source before extracting; ZIP CRC and member SHA-256 check the selected bytes too.
    for archive in archives:
        path = manifest.parent / archive["path"]
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != archive["sha256"]:
                raise ValueError(f"Archive checksum mismatch: {path.name}")
    for archive in archives:
        with zipfile.ZipFile(manifest.parent / archive["path"]) as source:
            for member in archive["members"]:
                content = source.read(member["name"])
                if hashlib.sha256(content).hexdigest() != member["sha256"]:
                    raise ValueError(f"Member checksum mismatch: {member['name']}")
                destination = manifest.parent / member["path"]
                if destination.exists():
                    if destination.read_bytes() != content:
                        raise ValueError(f"Refusing to overwrite changed file: {destination.name}")
                    continue
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    try:
                        stream.write(content)
                    except BaseException:
                        destination.unlink()
                        raise


if __name__ == "__main__":
    manifest = Path(__file__).with_name("guitarset-pilot.json")
    prepare(manifest)
    print(f"Prepared {len(json.loads(manifest.read_text())['cases'])} recordings; no network or inference used")
