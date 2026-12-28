#!/usr/bin/env python3
"""Plan text capacity and export a one-song A5 booklet and an A4 print PDF."""

import argparse
import hashlib
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, TTFError
from reportlab.pdfgen import canvas

FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
PAGE_W, PAGE_H = 148.5, 210.0
SAFE = 8.0
MAC_FONTS = Path("/System/Library/Fonts/Supplemental")
NEW_BOOK_STYLES = ("vintage", "modern-v1")
PRESETS = {
    "vintage": ("BerkshireSwash-Regular.ttf", "Cabin.ttf", "LibreBaskerville.ttf"),
    "modern-v1": ("BerkshireSwash-Regular.ttf", "LibreBaskerville.ttf", "LibreBaskerville.ttf"),
    # Keep previously saved V2 manifests renderable.
    "modern-v2": ("BarlowCondensed-SemiBold.ttf", "SourceSerif4-variable.ttf", "BarlowCondensed-Regular.ttf"),
}
ROLES = ("cover", "body", "folio")
INK = "#342a24"
INITIAL_SCALE = 1.35


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float

    @classmethod
    def parse(cls, data, name, safe=0):
        if not isinstance(data, (list, tuple)) or len(data) != 4:
            raise ValueError(f"{name}: expected [left, top, width, height] in mm.")
        x, y, w, h = map(float, data)
        if not all(math.isfinite(v) for v in (x, y, w, h)):
            raise ValueError(f"{name}: all coordinates must be finite.")
        if w <= 0 or h <= 0 or x < safe or y < safe or x + w > PAGE_W - safe + .0001 or y + h > PAGE_H - safe + .0001:
            raise ValueError(f"{name}: box lies outside the {safe:g} mm safe area.")
        return cls(x, y, w, h)

    def pdf(self):
        return self.x * mm, (PAGE_H - self.y - self.h) * mm, self.w * mm, self.h * mm


@dataclass(frozen=True)
class Lyric:
    text: str
    stanza_start: bool


def read_lyrics(path):
    result = []
    next_stanza = True
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            result.append(Lyric(line.rstrip(), next_stanza))
            next_stanza = False
        else:
            next_stanza = True
    if not result:
        raise ValueError("Add at least one sung line to the lyrics file.")
    return result


def load_fonts(style, overrides, base, portable=False, samples=None):
    samples = samples or {}
    if style not in PRESETS:
        raise ValueError(f"Unknown style {style!r}. Choose {', '.join(NEW_BOOK_STYLES)}.")
    unknown = set(overrides) - set(ROLES)
    if unknown:
        raise ValueError(f"Unknown font roles: {', '.join(sorted(unknown))}.")
    fonts = {}
    for role, bundled in zip(ROLES, PRESETS[style]):
        options = [(FONT_DIR / bundled, 0)]
        if not portable and role != "cover":
            system_name = None
            if style == "vintage":
                system_name = "GillSans.ttc" if role == "body" else "Baskerville.ttc"
            elif style == "modern-v1":
                system_name = "Baskerville.ttc"
            if system_name:
                options.insert(0, (MAC_FONTS / system_name, 0))
        spec = overrides.get(role)
        if spec:
            if isinstance(spec, str):
                spec = {"path": spec}
            options = [(base / spec["path"], int(spec.get("index", 0)))]
        sample = samples.get(role, "")
        if sample and not spec and not portable:
            options.extend((Path(f), 0) for f in (
                "/System/Library/Fonts/STHeiti Light.ttc",
                "/System/Library/Fonts/Supplemental/Songti.ttc",
                "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
                "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
                "C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simsun.ttc",
            ))
        reason = f"Missing font: {options[0][0]}"
        for path, index in options:
            if not path.is_file():
                continue
            alias = f"Songbook-{style}-{role}-{path.name}-{index}"
            try:
                pdfmetrics.registerFont(TTFont(alias, str(path), subfontIndex=index))
                checked_text(sample, alias)
            except (TTFError, ValueError) as error:
                reason = str(error).rstrip(".")
                continue
            fonts[role] = alias
            break
        else:
            raise ValueError(f"{role}: {reason}. Specify a compatible embeddable TTF/TTC.")
    return fonts


def checked_text(text, font):
    glyphs = pdfmetrics.getFont(font).face.charToGlyph
    missing = sorted({ch for ch in text if not ch.isspace() and not glyphs.get(ord(ch))})
    if missing:
        raise ValueError(f"Font cannot render {''.join(missing[:14])!r}. Set an embeddable font for this role.")


def opening_letter(lines):
    """First sung letter in stanza one, regardless of page or block breaks."""
    for number, line in enumerate(lines, 1):
        if number > 1 and line.stanza_start:
            break
        for char in line.text:
            if char.isalpha():
                return number, char
    return None, None


def initial_face(body, char):
    # Match by face name: TTC indices may vary with the system font version.
    if pdfmetrics.getFont(body).face.name == b"GillSans":
        path = MAC_FONTS / "GillSans.ttc"
        if path.is_file():
            for index in (4, 1):
                try:
                    candidate = TTFont("Songbook-GillInitial", str(path), subfontIndex=index)
                except (TTFError, IndexError):
                    continue
                if (candidate.face.name in (b"GillSans-SemiBold", b"GillSans-Bold")
                        and candidate.face.charToGlyph.get(ord(char))):
                    pdfmetrics.registerFont(candidate)
                    return candidate.fontName
    # Keep the same family and glyph coverage. Thicken just this letter in PDF.
    return body


def opening_style(lines, font, vintage):
    if vintage:
        number, char = opening_letter(lines)
        if char:
            return number, initial_face(font, char)
    return None, None


def wrap_line(text, font, size, max_width, initial_font=None):
    checked_text(text, font)
    tokens = re.findall(r"\S+\s*", text)
    rows = []
    pending = bool(initial_font)
    if pending:
        char = next(ch for ch in text if ch.isalpha())
        extra = (pdfmetrics.stringWidth(char, initial_font, size * INITIAL_SCALE)
                 - pdfmetrics.stringWidth(char, font, size))

    def fits(candidate):
        width = pdfmetrics.stringWidth(candidate, font, size)
        if pending and any(c.isalpha() for c in candidate):
            width += extra
        return width <= max_width

    def emit(row):
        nonlocal pending
        rows.append(row.rstrip())
        if pending and any(c.isalpha() for c in row):
            pending = False

    current = ""
    for token in tokens:
        if fits((current + token).rstrip()):
            current += token
            continue
        if current:
            emit(current)
        current = token
        while not fits(current.rstrip()):
            # Unbroken long words and CJK lines can still take a physical wrap.
            split = 1
            if not fits(current[0]):
                raise ValueError("The lyric box is narrower than one letter at the selected size.")
            while split < len(current) and fits(current[:split + 1]):
                split += 1
            emit(current[:split])
            current = current[split:].lstrip()
    if current:
        emit(current)
    return rows


def positive(value, name):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be a positive finite number.")
    return number


def page_pairs(total):
    if total < 4 or total % 4:
        raise ValueError("The total page count must be a positive multiple of four.")
    return [
        pair
        for sheet in range(total // 4)
        for pair in ((total - 1 - 2 * sheet, 2 * sheet), (2 * sheet + 1, total - 2 - 2 * sheet))
    ]


def paginate(lines, counts, capacity):
    """Find a low-cost sequence of breaks for each possible sheet remainder."""
    # Only the residue of the number of leaves affects the cost of padding.
    n = len(lines)
    best = [{} for _ in range(n + 1)]
    best[0][0] = (0, None)
    for start in range(n):
        used = joins = 0
        for end in range(start + 1, n + 1):
            boundary = end > start + 1 and lines[end - 1].stanza_start
            joins += int(boundary)
            used += counts[end - 1] + (0.5 if boundary else 0)
            if used > capacity:
                break
            splits_after = end < n and not lines[end].stanza_start
            splits_before = not lines[start].stanza_start
            # A whole stanza normally wins. Prefer combining two short stanzas
            # over breaking one, and avoid fragments and crowded text areas.
            cost = 6 * joins + 8 * splits_after + .18 * used ** 2 / capacity
            if splits_after and lines[end - 1].text.endswith((".", "!", "?", "。", "！", "？")):
                cost -= .8
            if n > 3 and (splits_before or splits_after) and end - start == 1:
                cost += 19
            if joins and (splits_before or splits_after):
                cost += 14
            if joins > 1:
                cost += 18 * (joins - 1)
            for residue, (prev, _) in best[start].items():
                key = (residue + 1) % 4
                if key not in best[end] or prev + cost < best[end][key][0]:
                    best[end][key] = (prev + cost, (start, residue))
    key = min(best[n], key=lambda r: best[n][r][0] + 13 * ((2 - r) % 4))
    ranges = []
    while n:
        start, key = best[n][key][1]
        ranges.append([start + 1, n])
        n = start
    return ranges[::-1]


def measure(args):
    source = Path(args.lyrics).resolve()
    change = {"body": str(Path(args.body_font).resolve())} if args.body_font else {}
    lines = read_lyrics(source)
    sample = {"body": "".join(line.text for line in lines)}
    font = load_fonts(args.style, change, source.parent, args.portable_fonts, sample)["body"]
    default_size = 12.5 if args.style == "vintage" else 13.5
    size = positive(default_size if args.size_pt is None else args.size_pt, "type size")
    leading = positive(size * 1.28 if args.leading_pt is None else args.leading_pt, "line leading")
    width = positive(args.width_mm, "text width") * mm
    height_mm = args.height_mm if args.height_mm is not None else (52 if args.style == "vintage" else 78)
    usable = positive(height_mm, "text height") * mm
    per_page = math.floor((usable - size * .20) / leading)
    if per_page < 1:
        raise ValueError("The specified box is too shallow for a lyric line.")
    first, face = opening_style(lines, font, args.style == "vintage")
    counts = [len(wrap_line(line.text, font, size, width, face if n == first else None))
              for n, line in enumerate(lines, 1)]
    if max(counts) > per_page:
        raise ValueError("A single source line does not fit the specified box.")
    ranges = paginate(lines, counts, per_page)
    total = len(ranges) + 2 + int(len(lines) == 1)
    padded = total + (-total % 4)
    print(json.dumps({
        "source_lines": len(lines),
        "wrapped_lines": sum(counts),
        "stanzas": sum(line.stanza_start for line in lines),
        "height_mm": height_mm,
        "suggested_art_only_leaves": 1 if len(lines) == 1 else 0,
        "lines_per_box": per_page,
        "capacity_estimate_ranges": ranges,
        "lyric_pages_estimate": len(ranges),
        "covers": 2,
        "intentional_padding_leaves": padded - total,
        "total_pages_estimate": padded,
        "a4_sheets_estimate": padded // 4,
    }, ensure_ascii=False, indent=2))


def apply_clip(pdf, rect):
    path = pdf.beginPath()
    path.rect(*rect)
    pdf.clipPath(path, fill=0, stroke=0)


def image_on(pdf, spec, base, default_box, default_fit):
    if not spec:
        return
    if isinstance(spec, str):
        spec = {"path": spec}
    box = Box.parse(spec["box_mm"], "image box") if "box_mm" in spec else default_box
    fit = spec.get("fit", default_fit)
    if fit not in ("contain", "cover"):
        raise ValueError("Image fit must be contain or cover.")
    crop = spec.get("crop", [0, 0, 1, 1])
    l, t, cw, ch = map(float, crop)
    if not (0 <= l < 1 and 0 <= t < 1 and cw > 0 and ch > 0 and l + cw <= 1.000001 and t + ch <= 1.000001):
        raise ValueError("Image crop must be a positive proportional [left, top, width, height] inside the source.")
    reader = ImageReader(str(base / spec["path"]))
    image_w, image_h = reader.getSize()
    x, y, w, h = box.pdf()
    scale = (max if fit == "cover" else min)(w / (cw * image_w), h / (ch * image_h))
    tw, th = image_w * scale, image_h * scale
    region_w, region_h = tw * cw, th * ch
    pdf.saveState()
    apply_clip(pdf, (x, y, w, h))
    if crop != [0, 0, 1, 1]:
        apply_clip(pdf, (x + (w - region_w) / 2, y + (h - region_h) / 2, region_w, region_h))
    pdf.drawImage(reader, x + (w - region_w) / 2 - l * tw,
                  y + (h - region_h) / 2 - (1 - t - ch) * th, tw, th, mask="auto")
    pdf.restoreState()


def lyric_block(pdf, block, lines, font, default_size, default_leading, vintage, opening):
    box = Box.parse(block["box_mm"], "lyric block", SAFE)
    x, y, width, height = box.pdf()
    start, end = block["lines"]
    size = positive(block.get("size_pt", default_size), "lyric type size")
    leading = positive(block.get("leading_pt", default_leading or size * 1.28), "lyric leading")
    align = block.get("align", "left")
    if align not in ("left", "center"):
        raise ValueError("Lyric alignment must be left or center.")
    first, face = opening
    has_initial = first is not None and start <= first <= end
    # Preserve explicit legacy options only in the two screen-print presets.
    legacy = not vintage and block.get("initial", False)
    rows = []
    label = block.get("label", "")
    if label:
        checked_text(label, font)
        rows.append((label, size * .76, 0, None))
    for index, line in enumerate(lines[start - 1:end]):
        pending = start + index == first
        extra = pdfmetrics.stringWidth(line.text[0], font, size * .28) if legacy and index == 0 else 0
        wrapped = wrap_line(line.text, font, size, width - extra, face if pending else None)
        for offset, row in enumerate(wrapped):
            pos = None
            if pending:
                pos = next((i for i, ch in enumerate(row) if ch.isalpha()), None)
                pending = pos is None
            elif legacy and not index and not offset:
                pos = 0
            rows.append((row, size, leading * .5 if index and not offset and line.stanza_start else 0,
                         pos))
    baseline = y + height - size * (1.25 if has_initial or legacy else 1.02)
    advance = 0
    ink = HexColor(block.get("ink", INK))
    pdf.setFillColor(ink)
    for row, font_size, gap, pos in rows:
        baseline -= advance + gap
        pos0 = pos if pos is not None else 0
        init_size = font_size * (INITIAL_SCALE if vintage else 1.28) if pos is not None else font_size
        init_font = face if vintage and pos is not None else font
        init_width = pdfmetrics.stringWidth(row[pos0], init_font, init_size)
        actual_width = init_width + pdfmetrics.stringWidth(row[:pos0] + row[pos0+1:], font, font_size)
        if baseline - font_size * .25 < y or actual_width > width + .01:
            raise ValueError(f"Lyrics {start}–{end} overflow the text box. Enlarge it or adjust the layout.")
        left = x if align == "left" else x + (width - actual_width) / 2
        stroke = vintage and pos is not None and init_font == font
        if stroke:
            pdf.saveState()
            pdf.setStrokeColor(ink)
            pdf.setLineJoin(1)
            pdf.setLineWidth(init_size * .022)
        t = pdf.beginText(left, baseline)
        if pos0:
            t.setFont(font, font_size)
            t.textOut(row[:pos0])
        if stroke:
            t.setTextRenderMode(2)
        t.setFont(init_font, init_size)
        t.textOut(row[pos0])
        if stroke:
            t.setTextRenderMode(0)
        t.setFont(font, font_size)
        t.textOut(row[pos0+1:])
        pdf.drawText(t)
        if stroke:
            pdf.restoreState()
        advance = leading


def cover_text(pdf, title, subtitle, cover, font, vintage, title_size):
    default = [20, 9, 108.5, 26] if vintage else [13, 12, 122.5, 45]
    x, y, width, height = Box.parse(cover.get("title_box_mm", default), "cover title", SAFE).pdf()
    heading, sub_size = [], 0
    size = positive(title_size, "cover title size")
    while size >= 20:
        heading = wrap_line(title, font, size, width)
        sub_size = min(size * .42, 15)
        if len(heading) * size * 1.08 + (sub_size * 1.5 if subtitle else 0) <= height:
            break
        size -= 1
    else:
        raise ValueError("The cover title needs a larger reserved area.")
    pdf.setFillColor(HexColor(cover.get("ink", "#684438" if vintage else INK)))
    pdf.setFont(font, size)
    total_h = len(heading) * size * 1.08 + (sub_size * 1.50 if subtitle else 0)
    baseline = y + (height + total_h) / 2 - size * .93
    for row in heading:
        pdf.drawCentredString(x + width / 2, baseline, row)
        baseline -= size * 1.08
    if subtitle:
        checked_text(subtitle, font)
        while pdfmetrics.stringWidth(subtitle, font, sub_size) > width and sub_size > 9:
            sub_size -= .5
        if pdfmetrics.stringWidth(subtitle, font, sub_size) > width:
            raise ValueError("The cover subtitle needs a wider reserved area.")
        pdf.setFont(font, sub_size)
        pdf.drawCentredString(x + width / 2, baseline + size * .40, subtitle)


def credits(pdf, back, font):
    lines = back.get("credit_lines", [])
    x, y, width, height = Box.parse(back.get("credit_box_mm", [15, 167, 118.5, 33]), "back credits", SAFE).pdf()
    spacing, size = 14, 10.5
    if len(lines) * spacing > height:
        raise ValueError("Back cover credits overflow the reserved area.")
    pdf.setFillColor(HexColor(back.get("ink", INK)))
    pdf.setFont(font, size)
    for i, line in enumerate(lines):
        checked_text(line, font)
        if pdfmetrics.stringWidth(line, font, size) > width:
            raise ValueError("A back cover credit needs a wider box or shorter line.")
        pdf.drawCentredString(x + width / 2, y + height - size - i * spacing, line)


def folio(pdf, number, preset, font, ink):
    label = str(number)
    y, size = 9.5 * mm, 10.5
    color = HexColor(ink)
    pdf.setStrokeColor(color)
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    pdf.setLineWidth(.55)
    pdf.setLineCap(1)
    if preset == "vintage":
        center = PAGE_W * mm / 2
        pdf.drawCentredString(center, y, label)
        distance = pdfmetrics.stringWidth(label, font, size) / 2 + 4.7
        for direction in (-1, 1):
            start = center + direction * distance
            wave = pdf.beginPath()
            wave.moveTo(start, y + 3.5)
            wave.curveTo(start + direction * 2, y + 6,
                         start + direction * 5, y + 1, start + direction * 8, y + 3.5)
            pdf.drawPath(wave)
        return

    is_left = number % 2 == 1
    direction = 1 if is_left else -1
    x = (10 if is_left else PAGE_W - 10) * mm
    (pdf.drawString if is_left else pdf.drawRightString)(x, y, label)
    if preset == "modern-v1":
        start = x + direction * (pdfmetrics.stringWidth(label, font, size) + 5)
        arc = pdf.beginPath()
        arc.moveTo(start, y + 2.4)
        arc.lineTo(start + direction * 18, y + 2.4)
        arc.curveTo(start + direction * 22, y + 2.4, start + direction * 24, y + 3.7,
                    start + direction * 24.5, y + 5.1)
        pdf.drawPath(arc)
        pdf.setLineWidth(.44)
        pdf.line(start + direction * 2, y + .3, start + direction * 15, y + .3)


def modern_image_box(blocks):
    if not blocks:
        return Box(16, 44, 116.5, 119)
    boxes = [Box.parse(block["box_mm"], "lyric block", SAFE) for block in blocks]
    gaps, current = [], 12.0
    for box in sorted(boxes, key=lambda box: box.y):
        if box.y > current:
            gaps.append((current, box.y))
        current = max(current, box.y + box.h)
    if current < 190:
        gaps.append((current, 190))
    if not gaps:
        raise ValueError("Lyrics leave no default image area; provide an image box or revise the layout.")
    top, bottom = max(gaps, key=lambda limits: limits[1] - limits[0])
    if bottom - top < 24:
        raise ValueError("The largest open area is too short for the default image; set a specific image box.")
    height = min(110., bottom - top - 20.)
    return Box(16, (top + bottom - height) / 2, 116.5, height)


def validate_pages(pages, line_count):
    covered = []
    for page in pages:
        blocks = page.get("blocks", [])
        if page.get("blank"):
            if blocks or page.get("image") or page.get("art_only"):
                raise ValueError("A blank leaf cannot contain text or artwork.")
        elif not page.get("image"):
            raise ValueError("Every illustrated leaf needs its inspected artwork.")
        elif bool(blocks) == bool(page.get("art_only")):
            raise ValueError("Use either lyric blocks or art_only: true for an illustrated leaf.")
        for block in blocks:
            start, end = block["lines"]
            if type(start) is not int or type(end) is not int or not (1 <= start <= end <= line_count):
                raise ValueError(f"Invalid lyric range: {block['lines']}.")
            covered.extend(range(start, end + 1))
    if covered != list(range(1, line_count + 1)):
        raise ValueError("Lyric ranges must include every source line exactly once in reading order.")


def render(args):
    manifest_path = Path(args.manifest).resolve()
    base = manifest_path.parent
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    style = data.get("style", "vintage")
    vintage = style == "vintage"
    title = data["title"].strip()
    if not title:
        raise ValueError("Provide a nonempty booklet title.")
    subtitle = data.get("subtitle", "").strip()
    lines = read_lyrics(base / data["lyrics"])
    cover, back = data.get("cover", {}), data.get("back", {})
    pages = data["pages"]
    validate_pages(pages, len(lines))
    if not cover.get("image") or not back.get("image"):
        raise ValueError("Both covers need inspected artwork before preview.")
    labels = [block.get("label", "") for page in pages for block in page.get("blocks", [])]
    samples = {"cover": title + subtitle, "folio": "0123456789",
               "body": "".join(line.text for line in lines) + "".join(labels + back.get("credit_lines", []))}
    fonts = load_fonts(style, data.get("fonts", {}), base, args.portable_fonts, samples)
    opening = opening_style(lines, fonts["body"], vintage)
    default_size = positive(data.get("body_size_pt", 12.5 if vintage else 13.5), "body size")
    default_leading = positive(data["leading_pt"], "body leading") if "leading_pt" in data else None
    full = Box(0, 0, PAGE_W, PAGE_H)
    padding = (-(len(pages) + 2)) % 4
    total = len(pages) + padding + 2

    def draw_leaf(pdf, index, half):
        pdf.saveState()
        pdf.translate(half * PAGE_W * mm, 0)
        apply_clip(pdf, full.pdf())
        if index == 0:
            image_on(pdf, cover.get("image"), base, full if vintage else Box(19, 57, 110.5, 132),
                     "cover" if vintage else "contain")
            cover_text(pdf, title, subtitle, cover, fonts["cover"], vintage, data.get("title_size_pt", 35))
        elif index == total - 1:
            image_on(pdf, back.get("image"), base, full if vintage else Box(22, 40, 104.5, 112),
                     "cover" if vintage else "contain")
            credits(pdf, back, fonts["body"])
        elif index <= len(pages):
            page = pages[index - 1]
            blocks = page.get("blocks", [])
            image = page.get("image")
            if image:
                explicit = isinstance(image, dict) and "box_mm" in image
                box = full if vintage or explicit else modern_image_box(blocks)
                image_on(pdf, image, base, box, "cover" if vintage else "contain")
            for block in blocks:
                lyric_block(pdf, block, lines, fonts["body"], default_size, default_leading, vintage, opening)
            if not page.get("blank"):
                folio(pdf, index, style, fonts["folio"], page.get("folio_ink", INK))
        pdf.restoreState()

    output = Path(args.out_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", title).strip(" .") or "歌词绘本"
    while len(stem.encode("utf-8")) > 200:
        stem = stem[:-1]
    preview = args.command == "preview"
    reading = stem + ("-预览版.pdf" if preview else "-阅读版.pdf")
    documents = {reading: (PAGE_W, [(i,) for i in range(total)])}
    if not preview:
        documents[stem + "-A4打印版.pdf"] = (PAGE_W * 2, page_pairs(total))
        if args.covers:
            documents[stem + "-封面.pdf"] = (PAGE_W, [(0,)])
            documents[stem + "-封底.pdf"] = (PAGE_W, [(total - 1,)])
    labels = ["封面"] + [f"内页 {i:02d}" for i in range(1, total - 1)] + ["封底"]
    with TemporaryDirectory(prefix=".songbook-", dir=output) as temporary:
        staging = Path(temporary)
        for filename, (width, sheets) in documents.items():
            pdf = canvas.Canvas(str(staging / filename), pagesize=(width * mm, PAGE_H * mm), pageCompression=1, invariant=1)
            pdf.setTitle(title)
            pdf.setSubject("A4 landscape, print at 100%, short-edge duplex" if width > PAGE_W else "A5 folded booklet")
            for indices in sheets:
                if filename == reading:
                    bookmark = f"leaf-{indices[0]}"
                    pdf.bookmarkPage(bookmark)
                    pdf.addOutlineEntry(labels[indices[0]], bookmark)
                for column, index in enumerate(indices):
                    draw_leaf(pdf, index, column)
                pdf.showPage()
            pdf.save()
            if filename == reading:
                digest = hashlib.sha256((staging / reading).read_bytes()).hexdigest()
                if not preview:
                    approved = Path(args.approved_preview)
                    if hashlib.sha256(approved.read_bytes()).hexdigest() != digest:
                        raise ValueError("The book differs from the confirmed preview. Show a fresh preview before export.")
        for filename in documents:
            (staging / filename).replace(output / filename)
    print(json.dumps({
        "style": style,
        "source_lines": len(lines),
        "stage": "preview" if preview else "final",
        "reading_sha256": digest,
        "page_labels": labels,
        "reading_order_pages": total,
        "padded_blank_pages": padding,
        "a4_print_sides": total // 2,
        "a4_sheets": total // 4,
        "outputs": [str(output / filename) for filename in documents],
    }, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("measure", help="Estimate lyric capacity for a given text box.")
    plan.add_argument("lyrics")
    plan.add_argument("--style", choices=NEW_BOOK_STYLES, default="vintage")
    plan.add_argument("--width-mm", type=float, default=110)
    plan.add_argument("--height-mm", type=float, help="Default 52 vintage, 78 modern-v1")
    plan.add_argument("--size-pt", type=float)
    plan.add_argument("--leading-pt", type=float)
    plan.add_argument("--body-font")
    plan.add_argument("--portable-fonts", action="store_true")
    for name in ("preview", "render"):
        export = commands.add_parser(name, help="Make a proof" if name == "preview" else "Export the confirmed proof and A4 imposition")
        export.add_argument("manifest")
        export.add_argument("--out-dir", required=True)
        export.add_argument("--portable-fonts", action="store_true")
        if name == "render":
            export.add_argument("--approved-preview", required=True, help="Exact PDF shown to and approved by the user")
            export.add_argument("--covers", action="store_true", help="Also export separately requested covers")
    args = parser.parse_args()
    try:
        (measure if args.command == "measure" else render)(args)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.exit(1, f"songbook: {error}\n")


if __name__ == "__main__":
    main()
