from __future__ import annotations

import json
from pathlib import Path

import fitz
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "Merchant solutions.pdf"
OUT = ROOT / "tmp" / "pdfs"
TEXT_DIR = OUT / "pages"
RENDER_DIR = OUT / "renders"
CONTACT_DIR = OUT / "contact_sheets"


def main() -> None:
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    CONTACT_DIR.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(PDF)
    records: list[dict[str, object]] = []
    thumbnails: list[tuple[int, Path]] = []

    for index, page in enumerate(doc):
        page_number = index + 1
        text = page.get_text("text").replace("\u00a0", " ").strip()
        record = {
            "page": page_number,
            "width": page.rect.width,
            "height": page.rect.height,
            "text": text,
        }
        records.append(record)
        (TEXT_DIR / f"page-{page_number:03d}.txt").write_text(
            text + "\n", encoding="utf-8"
        )

        # A compact but readable full-page render for visual inspection.
        pix = page.get_pixmap(matrix=fitz.Matrix(1.35, 1.35), alpha=False)
        render_path = RENDER_DIR / f"page-{page_number:03d}.png"
        pix.save(render_path)
        thumbnails.append((page_number, render_path))

    (OUT / "pages.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Eight slides per contact sheet keeps labels and major layout legible.
    for start in range(0, len(thumbnails), 8):
        batch = thumbnails[start : start + 8]
        thumb_width, thumb_height = 600, 338
        label_height = 30
        margin = 20
        sheet = Image.new(
            "RGB",
            (2 * thumb_width + 3 * margin, 4 * (thumb_height + label_height) + 5 * margin),
            "white",
        )
        draw = ImageDraw.Draw(sheet)
        for slot, (page_number, render_path) in enumerate(batch):
            image = Image.open(render_path).convert("RGB")
            image.thumbnail((thumb_width, thumb_height))
            row, col = divmod(slot, 2)
            x = margin + col * (thumb_width + margin)
            y = margin + row * (thumb_height + label_height + margin)
            draw.text((x, y), f"PDF page {page_number}", fill="black")
            sheet.paste(image, (x, y + label_height))
        first_page = batch[0][0]
        last_page = batch[-1][0]
        sheet.save(CONTACT_DIR / f"pages-{first_page:03d}-{last_page:03d}.png")

    print(f"Extracted and rendered {len(records)} pages to {OUT}")


if __name__ == "__main__":
    main()
