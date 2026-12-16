#!/usr/bin/env python3
"""Optional contact sheets of labeled reading-order PDF pages."""
import argparse
from pathlib import Path
try:
    import pymupdf as fitz
except ImportError:
    import fitz
from PIL import Image, ImageDraw, ImageFont


def overview(source):
    font_path = Path(__file__).resolve().parent.parent / "assets/fonts/Cabin.ttf"
    font = ImageFont.truetype(str(font_path), 18)
    with fitz.open(source) as doc:
        if not len(doc) or any(p.rect.width >= p.rect.height for p in doc):
            raise ValueError("Expected a portrait reading-order proof.")
        labels = {page - 1: title for _, title, page in doc.get_toc()}
        for start in range(0, len(doc), 8):
            count = min(8, len(doc) - start)
            board = Image.new("RGB", (750, 552 * ((count + 1) // 2)), "#edf1ef")
            draw = ImageDraw.Draw(board)
            for slot in range(count):
                i = start + slot
                page = doc[i]
                pix = page.get_pixmap(matrix=fitz.Matrix(350 / page.rect.width, 350 / page.rect.width),
                                      colorspace=fitz.csRGB, alpha=False)
                left, top = 12 + slot % 2 * 375, slot // 2 * 552
                board.paste(Image.frombytes("RGB", (pix.width, pix.height), pix.samples), (left, top+40))
                draw.text((left, top+10), f"PDF {i+1:02d}", font=font, fill="#344946")
                label = labels.get(i)
                if label:
                    with fitz.open() as tile:
                        caption = tile.new_page(width=140, height=32)
                        caption.draw_rect(caption.rect, color=None, fill=(237/255,241/255,239/255))
                        caption.insert_text((0,23), label, fontname="china-s", fontsize=17, color=(.20,.29,.27))
                        pic = caption.get_pixmap()
                        board.paste(Image.frombytes('RGB', (pic.width,pic.height),pic.samples), (left+85,top+4))
            target = source.with_name(f"{source.stem}-{start+1:02d}-{start+count:02d}.jpg")
            board.save(target, quality=93, subsampling=0)
            print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof", type=Path)
    overview(parser.parse_args().proof)
