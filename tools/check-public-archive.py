"""Verify the ZIPs distributed on the public release page."""
import argparse
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

PACKS = {
    "authguidance-build-kit.zip", "authguidance-static.zip", "authguidance-methods.zip",
    "authguidance-visuals.zip", "authguidance-rollout-images.zip", "authguidance-architecture.zip",
}
SOURCE_FILES = {
    "BUILD.md", "azure/package.sh", "tools/package-static.sh", "azure/pilot.bicep",
    "azure/Configure-Pair.ps1", "profiles/security-keys.json", "server/AuthGuidance.csproj",
    "server/Program.cs", "server/packages.lock.json", "tests/Pair.Tests.ps1",
}


def verify(path):
    if path.name not in PACKS:
        raise ValueError(f"Unexpected public archive: {path.name}")
    with ZipFile(path) as archive:
        files = set()
        for entry in archive.infolist():
            name = PurePosixPath(entry.filename)
            if name.is_absolute() or ".." in name.parts or "\\" in entry.filename:
                raise ValueError(f"Unsafe archive path: {name}")
            if entry.is_dir():
                continue
            if name in files:
                raise ValueError(f"Duplicate entry: {name}")
            files.add(name)
            if {part.lower() for part in name.parts} & {".git", "bin", "obj", "build"}:
                raise ValueError(f"Private build directory: {name}")
            if name.suffix.lower() in {".dll", ".exe", ".pdb", ".so", ".dylib", ".zip", ".nupkg", ".pfx", ".p12", ".key"}:
                raise ValueError(f"Unexpected release content: {name}")
            with archive.open(entry) as stream:
                if stream.read(4).startswith((b"MZ", b"\x7fELF", b"PK\x03\x04")):
                    raise ValueError(f"Executable or nested archive: {name}")
        if archive.testzip() is not None or not files:
            raise ValueError(f"Corrupt or empty archive: {path}")
        if path.name == "authguidance-build-kit.zip":
            prefix = PurePosixPath("authguidance-build-kit")
            if any(name.parts[0] != prefix.name for name in files):
                raise ValueError("Unexpected source directory")
            if not {prefix / name for name in SOURCE_FILES} <= files:
                raise ValueError("Incomplete source build kit")
        print(f"{path.name}: verified {len(files)} files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+")
    for item in parser.parse_args().archives:
        verify(item)
