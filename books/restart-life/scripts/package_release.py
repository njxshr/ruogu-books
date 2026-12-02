#!/usr/bin/env python3
"""Package the checked Restart Life reading editions for GitHub Release."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

project = Path(__file__).resolve().parents[1]
config = json.loads((project / "book.json").read_text(encoding="utf-8"))
base = config["output_basename"]
markdown = project / "output" / "markdown" / f"{base}.md"
pdf = project / "output" / "pdf" / f"{base}.pdf"
epub = project / "output" / "epub" / f"{base}.epub"
release = project / "release"
preview = project / "assets" / "preview"
release.mkdir(parents=True, exist_ok=True)
preview.mkdir(parents=True, exist_ok=True)

shutil.copy2(pdf, release / "restart-life.pdf")
shutil.copy2(epub, release / "restart-life.epub")
shutil.copy2(project / "tmp" / "cover-final.jpg", preview / "cover.jpg")

archive_path = release / "restart-life-markdown.zip"
with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    archive.write(markdown, f"{base}.md")
    for asset in sorted((markdown.parent / "assets").iterdir()):
        if asset.is_file():
            archive.write(asset, f"assets/{asset.name}")

lines = []
for name in ("restart-life.pdf", "restart-life.epub", "restart-life-markdown.zip"):
    path = release / name
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    lines.append(f"{digest}  {name}")
    print(f"{name}: {path.stat().st_size} bytes; sha256={digest}")
checksums = release / "SHA256SUMS.txt"
checksums.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"SHA256SUMS.txt: {checksums.stat().st_size} bytes; sha256={hashlib.sha256(checksums.read_bytes()).hexdigest()}")
