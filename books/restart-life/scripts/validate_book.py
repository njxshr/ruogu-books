#!/usr/bin/env python3
"""Validate ebook artifacts and optionally render every PDF page for visual review."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as ET

try:
    from PIL import Image as PILImage
    from PIL import ImageDraw, ImageFont
    from pypdf import PdfReader
except ImportError as exc:
    raise SystemExit(
        "Missing validation dependency. Run with the Kimi Work managed Python runtime "
        "(it bundles Pillow and pypdf), or install them with pip. Original error: " + str(exc)
    ) from exc

from build_ebook import load_config


def page_has_xobject(page) -> bool:
    resources = page.get("/Resources")
    if not resources:
        return False
    resources = resources.get_object()
    xobjects = resources.get("/XObject")
    return bool(xobjects and len(xobjects.get_object()))


def validate_pdf(path: Path, config: dict) -> dict:
    if not path.exists() or path.stat().st_size < 10_000:
        raise ValueError(f"PDF is missing or implausibly small: {path}")
    reader = PdfReader(str(path))
    if len(reader.pages) < 4:
        raise ValueError(f"PDF is unexpectedly short: {len(reader.pages)} pages")
    metadata = reader.metadata or {}
    if str(metadata.get("/Title", "")) != config["title"]:
        raise ValueError("PDF title metadata does not match book.json")
    if str(metadata.get("/Author", "")) != config["author"]:
        raise ValueError("PDF author metadata does not match book.json")

    blank_pages = []
    for index, page in enumerate(reader.pages[1:], start=2):
        text = (page.extract_text() or "").strip()
        if not text and not page_has_xobject(page):
            blank_pages.append(index)
    if blank_pages:
        raise ValueError(f"Interior blank PDF pages detected: {blank_pages}")

    first_text = "\n".join((page.extract_text() or "") for page in reader.pages[1:6])
    for value in (config["title"], config["author"]):
        if value not in first_text:
            raise ValueError(f"PDF front matter text check failed for: {value}")
    return {"pages": len(reader.pages), "bytes": path.stat().st_size, "blank_pages": blank_pages}


def validate_markdown(path: Path, config: dict) -> dict:
    if not path.exists():
        raise ValueError(f"Markdown output is missing: {path}")
    text = path.read_text(encoding="utf-8")
    for value in (config["title"], config["author"]):
        if value not in text:
            raise ValueError(f"Markdown is missing configured metadata: {value}")
    headings = len(re.findall(r"(?m)^#{1,6}\s+", text))
    if headings < 2:
        raise ValueError("Markdown needs at least two headings")
    missing_images = []
    for raw in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
        if re.match(r"^[a-z]+://", raw, flags=re.I):
            continue
        if not (path.parent / raw).resolve().exists():
            missing_images.append(raw)
    if missing_images:
        raise ValueError(f"Packaged Markdown has missing images: {missing_images}")
    return {"characters": len(text), "headings": headings, "images": len(re.findall(r"!\[", text))}


def validate_epub(path: Path, config: dict, extract_dir: Path) -> dict:
    if not path.exists() or path.stat().st_size < 1_000:
        raise ValueError(f"EPUB is missing or implausibly small: {path}")
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True)
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if not names or names[0] != "mimetype":
            raise ValueError("EPUB mimetype must be the first ZIP member")
        if archive.read("mimetype") != b"application/epub+zip":
            raise ValueError("EPUB mimetype content is invalid")
        if archive.getinfo("mimetype").compress_type != zipfile.ZIP_STORED:
            raise ValueError("EPUB mimetype must be stored without compression")
        required = {"META-INF/container.xml", "OEBPS/content.opf", "OEBPS/nav.xhtml"}
        if missing := required - set(names):
            raise ValueError(f"EPUB is missing required files: {sorted(missing)}")
        for name in names:
            if name.endswith((".xhtml", ".opf", ".xml", ".ncx")):
                ET.fromstring(archive.read(name))
        archive.extractall(extract_dir)

    oebps = extract_dir / "OEBPS"
    opf = ET.parse(oebps / "content.opf").getroot()
    namespaces = {
        "opf": "http://www.idpf.org/2007/opf",
        "dc": "http://purl.org/dc/elements/1.1/",
        "xhtml": "http://www.w3.org/1999/xhtml",
    }
    title = opf.findtext("opf:metadata/dc:title", namespaces=namespaces)
    creator = opf.findtext("opf:metadata/dc:creator", namespaces=namespaces)
    language = opf.findtext("opf:metadata/dc:language", namespaces=namespaces)
    if (title, creator, language) != (config["title"], config["author"], config["language"]):
        raise ValueError("EPUB title, author, or language metadata does not match book.json")

    manifest = {
        item.attrib["id"]: item.attrib["href"]
        for item in opf.findall("opf:manifest/opf:item", namespaces)
    }
    for href in manifest.values():
        if not (oebps / unquote(href)).exists():
            raise ValueError(f"EPUB manifest target does not exist: {href}")
    for itemref in opf.findall("opf:spine/opf:itemref", namespaces):
        if itemref.attrib.get("idref") not in manifest:
            raise ValueError(f"EPUB spine references unknown manifest id: {itemref.attrib.get('idref')}")

    nav_path = oebps / "nav.xhtml"
    nav_root = ET.parse(nav_path).getroot()
    links = nav_root.findall(".//xhtml:a", namespaces)
    for link in links:
        href = unquote(link.attrib.get("href", ""))
        target_raw, _, anchor = href.partition("#")
        target = oebps / target_raw
        if not target.exists():
            raise ValueError(f"EPUB navigation target does not exist: {href}")
        if anchor:
            target_root = ET.parse(target).getroot()
            if not any(element.attrib.get("id") == anchor for element in target_root.iter()):
                raise ValueError(f"EPUB navigation anchor does not exist: {href}")

    for xhtml in oebps.glob("*.xhtml"):
        root = ET.parse(xhtml).getroot()
        for image in root.findall(".//xhtml:img", namespaces):
            source = unquote(image.attrib.get("src", ""))
            if source and not (xhtml.parent / source).resolve().exists():
                raise ValueError(f"EPUB image target does not exist: {xhtml.name} -> {source}")
    return {
        "bytes": path.stat().st_size,
        "manifest_items": len(manifest),
        "nav_links": len(links),
        "extract_dir": str(extract_dir),
    }


def numeric_sort(path: Path) -> int:
    numbers = re.findall(r"\d+", path.stem)
    return int(numbers[-1]) if numbers else 0


def render_pages_with_pypdfium(pdf_path: Path, pages_dir: Path) -> None:
    """Render every PDF page to JPEG with the pypdfium2 library (no external tools)."""
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise RuntimeError(
            "PDF rendering needs either pdftoppm (poppler) in PATH or the pypdfium2 Python package. "
            "The Kimi Work managed Python runtime bundles pypdfium2. Original error: " + str(exc)
        ) from exc
    pdf = pdfium.PdfDocument(str(pdf_path))
    try:
        for index in range(len(pdf)):
            bitmap = pdf[index].render(scale=100 / 72)
            bitmap.to_pil().convert("RGB").save(
                pages_dir / f"page-{index + 1}.jpg", "JPEG", quality=88
            )
    finally:
        pdf.close()


def render_pdf(pdf_path: Path, render_dir: Path) -> dict:
    executable = shutil.which("pdftoppm")
    if render_dir.exists():
        shutil.rmtree(render_dir)
    pages_dir = render_dir / "pages"
    contacts_dir = render_dir / "contact-sheets"
    pages_dir.mkdir(parents=True)
    contacts_dir.mkdir(parents=True)
    if executable:
        subprocess.run(
            [executable, "-jpeg", "-r", "100", str(pdf_path), str(pages_dir / "page")],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    else:
        render_pages_with_pypdfium(pdf_path, pages_dir)
    page_paths = sorted(pages_dir.glob("page-*.jpg"), key=numeric_sort)
    if not page_paths:
        raise RuntimeError("PDF rendering produced no page images")

    per_sheet, columns, rows = 12, 4, 3
    thumb_w, thumb_h, label_h, gap = 260, 370, 26, 14
    font = ImageFont.load_default()
    contact_paths = []
    for sheet_index in range(0, len(page_paths), per_sheet):
        batch = page_paths[sheet_index : sheet_index + per_sheet]
        sheet = PILImage.new(
            "RGB",
            (columns * (thumb_w + gap) + gap, rows * (thumb_h + label_h + gap) + gap),
            "#D9DEE3",
        )
        draw = ImageDraw.Draw(sheet)
        for slot, page_path in enumerate(batch):
            image = PILImage.open(page_path).convert("RGB")
            image.thumbnail((thumb_w, thumb_h), PILImage.Resampling.LANCZOS)
            x = gap + (slot % columns) * (thumb_w + gap) + (thumb_w - image.width) // 2
            y = gap + (slot // columns) * (thumb_h + label_h + gap) + (thumb_h - image.height) // 2
            draw.rectangle((x - 1, y - 1, x + image.width, y + image.height), fill="#FFFFFF", outline="#99A2AA")
            sheet.paste(image, (x, y))
            draw.text((gap + (slot % columns) * (thumb_w + gap), y + thumb_h + 5), f"Page {numeric_sort(page_path)}", fill="#111827", font=font)
        contact_path = contacts_dir / f"contact-{sheet_index // per_sheet + 1:03d}.jpg"
        sheet.save(contact_path, "JPEG", quality=90)
        contact_paths.append(str(contact_path))
    return {"rendered_pages": len(page_paths), "contact_sheets": contact_paths}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--render", action="store_true", help="Render all PDF pages and create contact sheets.")
    args = parser.parse_args()

    project = args.project.expanduser().resolve()
    config = load_config(project)
    basename = config["output_basename"]
    markdown_path = project / "output" / "markdown" / f"{basename}.md"
    pdf_path = project / "output" / "pdf" / f"{basename}.pdf"
    epub_path = project / "output" / "epub" / f"{basename}.epub"
    report = {
        "project": str(project),
        "markdown": validate_markdown(markdown_path, config),
        "pdf": validate_pdf(pdf_path, config),
        "epub": validate_epub(epub_path, config, project / "tmp" / "epub-inspect"),
    }
    if args.render:
        report["render"] = render_pdf(pdf_path, project / "tmp" / "pdf-render")
    report_path = project / "tmp" / "validation-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"REPORT={report_path}")


if __name__ == "__main__":
    main()
