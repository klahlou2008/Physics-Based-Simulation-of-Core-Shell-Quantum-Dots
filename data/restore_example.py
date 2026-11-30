"""Reassemble the 1,000-configuration example archive using only Python."""
import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent
ARCHIVE = "synthetic-cdse-cds.zip"
EXPECTED = "ae1e02b1d84dfe685fdf5a70a45d973f0c4d26542dd3a8f307ef5c721f7e5c62"


def restore(directory=ROOT):
    target = directory / ARCHIVE
    if target.exists():
        with target.open("rb") as current:
            if hashlib.file_digest(current, "sha256").hexdigest() == EXPECTED:
                return target
        raise ValueError(f"{target} already exists with different contents. Move it before retrying.")
    with NamedTemporaryFile(dir=directory, delete=False) as output:
        temp = Path(output.name)
    try:
        digest = hashlib.sha256()
        with temp.open("wb") as output:
            for number in range(1, 14):
                part = directory / "example-parts" / f"{ARCHIVE}.{number:03d}"
                data = part.read_bytes()
                digest.update(data)
                output.write(data)
        if digest.hexdigest() != EXPECTED:
            raise ValueError("Checksum mismatch. Download the archive parts again.")
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return target


if __name__ == "__main__":
    print(restore())
