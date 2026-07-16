#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pillow",
#     "reportlab",
# ]
# ///
"""Create front/back card sheets from one or more front images.

Run with:
    uv run --script make_centered_card_pdf.py "Druid Class.png" "Rogue Class.png"
"""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterable
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import white
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


POINTS_PER_INCH = 72
CARD_WIDTH = 2.5 * POINTS_PER_INCH
CARD_HEIGHT = 3.5 * POINTS_PER_INCH
DEFAULT_TOLERANCE_ZOOM = 1.05
BACK_IMAGE = Path("CardBackground.png")
OUTPUT_DIR = Path("output")
MAX_OUTPUT_STEM_LENGTH = 120
PAGE_SIZES = {
    "letter": letter,  # 8.5 x 11 inches
    "a4": A4,
}


def validate_image(image_path: Path) -> None:
    with Image.open(image_path):
        pass


def batched(items: list[Path], size: int) -> Iterable[list[Path]]:
    for index in range(0, len(items), size):
        yield items[index : index + size]


def short_front_name(image_path: Path) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", image_path.stem.lower()).strip("-")
    for suffix in ("-class", "-card", "-front"):
        if slug.endswith(suffix):
            slug = slug[: -len(suffix)]
    return slug[:18].strip("-") or "card"


def output_path_for(front_images: list[Path], output_dir: Path) -> Path:
    name_part = "-".join(short_front_name(front_image) for front_image in front_images)
    stem = f"card-sheets-{name_part}"
    if len(stem) > MAX_OUTPUT_STEM_LENGTH:
        stem = f"{stem[:MAX_OUTPUT_STEM_LENGTH].rstrip('-')}-{len(front_images)}-cards"
    return output_dir / f"{stem}.pdf"


def row_counts(card_count: int) -> list[int]:
    if not 1 <= card_count <= 6:
        raise ValueError("card_count must be between 1 and 6")
    if card_count <= 3:
        return [card_count]
    if card_count == 4:
        return [2, 2]
    if card_count == 5:
        return [3, 2]
    return [3, 3]


def card_centers(
    card_count: int,
    page_width: float,
    page_height: float,
) -> list[tuple[float, float]]:
    rows = row_counts(card_count)
    vertical_gap = (page_height - len(rows) * CARD_HEIGHT) / (len(rows) + 1)

    centers: list[tuple[float, float]] = []
    for row_index, cards_in_row in enumerate(rows):
        horizontal_gap = (page_width - cards_in_row * CARD_WIDTH) / (
            cards_in_row + 1
        )
        center_y = (
            page_height
            - vertical_gap * (row_index + 1)
            - CARD_HEIGHT * (row_index + 0.5)
        )
        for column_index in range(cards_in_row):
            center_x = (
                horizontal_gap * (column_index + 1)
                + CARD_WIDTH * (column_index + 0.5)
            )
            centers.append((center_x, center_y))
    return centers


def fill_page(pdf: canvas.Canvas, page_width: float, page_height: float) -> None:
    pdf.setPageSize((page_width, page_height))
    pdf.setFillColor(white)
    pdf.rect(0, 0, page_width, page_height, stroke=0, fill=1)


def draw_card(
    pdf: canvas.Canvas,
    image_path: Path,
    center_x: float,
    center_y: float,
    width: float = CARD_WIDTH,
    height: float = CARD_HEIGHT,
) -> None:
    validate_image(image_path)
    pdf.drawImage(
        ImageReader(str(image_path)),
        center_x - width / 2,
        center_y - height / 2,
        width=width,
        height=height,
        preserveAspectRatio=False,
        mask="auto",
    )


def build_pdf(
    front_images: list[Path],
    output_path: Path,
    page_size: str,
    tolerance_zoom: float,
) -> None:
    page_width, page_height = PAGE_SIZES[page_size]
    back_width = CARD_WIDTH * tolerance_zoom
    back_height = CARD_HEIGHT * tolerance_zoom
    validate_image(BACK_IMAGE)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pdf = canvas.Canvas(str(output_path), pagesize=(page_width, page_height))
    for front_group in batched(front_images, 6):
        centers = card_centers(len(front_group), page_width, page_height)

        fill_page(pdf, page_width, page_height)
        for front_image, (center_x, center_y) in zip(front_group, centers, strict=True):
            draw_card(pdf, front_image, center_x, center_y)
        pdf.showPage()

        fill_page(pdf, page_width, page_height)
        for center_x, center_y in centers:
            draw_card(
                pdf,
                BACK_IMAGE,
                center_x,
                center_y,
                width=back_width,
                height=back_height,
            )
        pdf.showPage()
    pdf.save()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create paired front/back PDF pages from one or more front card images."
    )
    parser.add_argument(
        "fronts",
        nargs="+",
        type=Path,
        help="Front card image path. Provide one or more; every six creates another page pair.",
    )
    parser.add_argument(
        "--output-dir",
        default=OUTPUT_DIR,
        type=Path,
        help="Directory where the generated PDF is written. Defaults to output/.",
    )
    parser.add_argument(
        "--tolerance-zoom",
        default=DEFAULT_TOLERANCE_ZOOM,
        type=float,
        help="Back card size multiplier. Defaults to 1.05 for 5%% larger backs.",
    )
    parser.add_argument(
        "--page-size",
        choices=PAGE_SIZES.keys(),
        default="letter",
        help="PDF page size. The default is standard US Letter: 8.5 x 11 inches.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = output_path_for(args.fronts, args.output_dir)
    build_pdf(
        front_images=args.fronts,
        output_path=output_path,
        page_size=args.page_size,
        tolerance_zoom=args.tolerance_zoom,
    )
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
