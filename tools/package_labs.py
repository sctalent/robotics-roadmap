"""Rebuild and verify the downloadable course kit after editing lab sources."""
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
kit = root / "labs"
with tempfile.TemporaryDirectory() as work:
    for block in (kit / "reference.txt").read_text().strip().split("\n\n"):
        command, expected = block.split("\n", 1)
        _, _, filename, *options = command.split()
        result = subprocess.check_output(
            [sys.executable, "-B", str(kit / filename), *options], cwd=work, text=True
        )
        if result.strip() != expected.strip():
            raise SystemExit(f"Reference mismatch for {command}")
    bundle = Path(work) / "robotics-lab-kit.zip"
    with ZipFile(bundle, "w") as archive:
        for path in sorted(kit.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                entry = ZipInfo("robotics-labs/" + path.relative_to(kit).as_posix())
                archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    (root / bundle.name).write_bytes(bundle.read_bytes())
