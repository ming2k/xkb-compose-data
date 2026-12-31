"""Regenerate the data snapshot from the pinned X.Org source archive."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tarfile

VERSION = "1.8.14"
SHA256 = "bbc78c46217174655c2b32b138ad119f3ac15f50808b4d0b3a2677a4b1afc950"


def generate(source, index):
    # Follow nls/Makefile.am and cpprules.in, preserving legacy encodings.
    raw = subprocess.run(
        ["cpp", "-traditional-cpp", "-P", "-undef", "-nostdinc", "-DWCHAR32=1", "-"],
        input=source, stdout=subprocess.PIPE, check=True,
    ).stdout
    lines = []
    for line in raw.split(b"\n"):
        line = re.sub(rb"^(\s*)XCOMM\b", rb"\1#", line.rstrip())
        line = line.replace(b"X11_LOCALEDATADIR/", b"%S/")
        if line:
            lines.append(line + b"\n")
    if index:
        # Upstream provides both plain and colon-delimited mappings.
        plain = [re.sub(rb"^([^#\s]\S*?):", rb"\1", line, count=1) for line in lines]
        lines = [line for line in plain if line.startswith(b"#") or b":" not in line] + lines
    return b"".join(lines)


def main(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
        sys.exit(f"Expected the official libX11-{VERSION}.tar.xz archive")
    root = f"libX11-{VERSION}"
    data = Path("data")
    with tarfile.open(archive) as tar:
        Path("COPYING.libX11").write_bytes(tar.extractfile(f"{root}/COPYING").read().rstrip() + b"\n")
        tables = set()
        for entry in tar:
            name = entry.name.removeprefix(f"{root}/nls/")
            if not re.fullmatch(r"(compose\.dir|locale\.alias|[\w.-]+/Compose)\.pre", name):
                continue
            path = data / name.removesuffix(".pre")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(generate(tar.extractfile(entry).read(), path.parent == data))
            tables.add(path)
    stale = set(data.glob("*/Compose")) - tables
    if stale:
        sys.exit(f"Review obsolete tables: {stale}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
