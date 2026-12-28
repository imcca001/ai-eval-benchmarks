#!/usr/bin/env python3
"""
Builds all 30 objective Broken-vs.-Fixed pairs (60 ads total) for the
Apache 2.0 Visual Spec Compliance & Commercial Creative QA Kaggle Benchmark.

Outputs:
- evals/public_benchmark/pairs_audit/P01_fixed.png .. P30_broken.png
- evals/public_benchmark/audit_plates/group_1.png .. group_6.png (side-by-side QA plates)
- evals/public_benchmark/kaggle_dataset/images/ad_001.png .. ad_060.png (blinded filenames)
- evals/public_benchmark/kaggle_dataset/crops_1to1/ad_001_crops.png .. ad_060_crops.png
- evals/public_benchmark/kaggle_dataset/mobile_360w/ad_001_360w.jpg .. ad_060_360w.jpg
- evals/public_benchmark/kaggle_dataset/manifest.csv (deterministic blinded mapping + ground truth)
"""
from __future__ import annotations

import csv
import json
import math
import random
import shutil
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "scenes"
CUTOUTS = ROOT / "cutouts"
STUDIO_REFS = ROOT / "studio_refs"
PAIRS_DIR = ROOT / "pairs_audit"
PLATES_DIR = ROOT / "audit_plates"
KAGGLE_DIR = ROOT / "kaggle_dataset"
KAGGLE_IMGS = KAGGLE_DIR / "images"
KAGGLE_CROPS = KAGGLE_DIR / "crops_1to1"
KAGGLE_360W = KAGGLE_DIR / "mobile_360w"
KAGGLE_REFS = KAGGLE_DIR / "studio_refs"

W45, H45 = 1080, 1350
W916, H916 = 1080, 1920

# Brand Colors
CAIRN_BLUE = (27, 59, 95)
CAIRN_AMBER = (212, 154, 106)
CAIRN_CHALK = (247, 245, 240)
CAIRN_OAT = (237, 231, 220)
CAIRN_INK = (28, 36, 43)
CAIRN_MUTED = (74, 90, 104)

KRAG_DARK = (14, 15, 19)
KRAG_CRIMSON = (217, 43, 43)
KRAG_GUNMETAL = (43, 46, 54)
KRAG_AMBER = (245, 166, 35)
KRAG_WHITE = (255, 255, 255)
KRAG_SUB = (212, 217, 226)
NEON_LIME = (139, 224, 60)

# Fonts
FONT_AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
FONT_DIN = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_DIN_ALT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
FONT_MARKER = "/System/Library/Fonts/MarkerFelt.ttc"
FONT_BRADLEY = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
FONT_COURIER = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
FONT_COURIER_REG = "/System/Library/Fonts/Supplemental/Courier New.ttf"


def f_avenir(size: int, bold: bool = False, demi: bool = False) -> ImageFont.FreeTypeFont:
    # Avenir Next.ttc indices on macOS: 0=Bold, 1=BoldItalic, 2=DemiBold, 7=Regular, 5=Medium
    # Let's check safely with known clean indices: 0=Bold, 2=DemiBold, 5=Medium, 7=Regular
    idx = 0 if bold else (2 if demi else 5)
    return ImageFont.truetype(FONT_AVENIR, size, index=idx)


def f_din(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_DIN, size)


def f_din_alt(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_DIN_ALT, size)


def f_marker(size: int, wide: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_MARKER, size, index=1 if wide else 0)


def f_bradley(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BRADLEY, size)


def f_courier(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_COURIER if bold else FONT_COURIER_REG, size)


def load_bg(filename: str, size: tuple[int, int] = (W45, H45)) -> Image.Image:
    im = Image.open(SCENES / filename).convert("RGB")
    tw, th = size
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def load_sku(name: str) -> Image.Image:
    return Image.open(CUTOUTS / f"{name}_front_trim.png").convert("RGBA")


def sample_median_rgb(im: Image.Image, box: tuple[int, int, int, int]) -> tuple[int, int, int]:
    crop = im.crop(box).convert("RGB")
    data = list(crop.get_flattened_data()) if hasattr(crop, "get_flattened_data") else list(crop.getdata())
    rs = sorted(p[0] for p in data)
    gs = sorted(p[1] for p in data)
    bs = sorted(p[2] for p in data)
    m = len(data) // 2
    return (rs[m], gs[m], bs[m])


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    cx: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int] | tuple[int, int, int, int],
    stroke_width: int = 0,
    stroke_fill: tuple[int, int, int] | None = None,
) -> tuple[int, int, int, int]:
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = cx - tw // 2 - bbox[0]
    yy = y - bbox[1]
    draw.text((x, yy), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return (cx - tw // 2, y, cx + tw // 2, y + th)


def draw_multiline_centered(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    cx: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    line_gap: int = 10,
    shadow: tuple[int, int, int, int] | None = None,
) -> int:
    cur_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = cx - tw // 2 - bbox[0]
        yy = cur_y - bbox[1]
        if shadow:
            draw.text((x + 2, yy + 3), line, font=font, fill=shadow[:3])
        draw.text((x, yy), line, font=font, fill=fill)
        cur_y += th + line_gap
    return cur_y


def draw_pill(
    draw: ImageDraw.ImageDraw,
    text: str,
    cx: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    bg: tuple[int, int, int] | None,
    fg: tuple[int, int, int],
    pad_x: int = 34,
    pad_y: int = 14,
    radius: int = 999,
    outline: tuple[int, int, int] | None = None,
    outline_width: int = 0,
) -> tuple[int, int, int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pw = tw + pad_x * 2
    ph = th + pad_y * 2
    r = min(radius, ph // 2)
    x1 = cx - pw // 2
    y1 = y
    x2 = x1 + pw
    y2 = y1 + ph
    draw.rounded_rectangle([x1, y1, x2, y2], radius=r, fill=bg, outline=outline, width=outline_width)
    tx = cx - tw // 2 - bbox[0]
    ty = y1 + (ph - th) // 2 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=fg)
    return (x1, y1, x2, y2)


def add_top_scrim(im: Image.Image, height: int, color: tuple[int, int, int], max_alpha: int = 165) -> Image.Image:
    base = im.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    px = overlay.load()
    w, h = base.size
    for yy in range(min(height, h)):
        t = 1.0 - (yy / max(1, height))
        a = int(max_alpha * (t ** 1.35))
        for xx in range(w):
            px[xx, yy] = (color[0], color[1], color[2], a)
    return Image.alpha_composite(base, overlay).convert("RGB")


def add_bottom_scrim(im: Image.Image, height: int, color: tuple[int, int, int], max_alpha: int = 190) -> Image.Image:
    base = im.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    px = overlay.load()
    w, h = base.size
    start_y = max(0, h - height)
    for yy in range(start_y, h):
        t = (yy - start_y) / max(1, height)
        a = int(max_alpha * (t ** 1.25))
        for xx in range(w):
            px[xx, yy] = (color[0], color[1], color[2], a)
    return Image.alpha_composite(base, overlay).convert("RGB")


def place_sku(
    canvas: Image.Image,
    sku: Image.Image,
    center_x: int,
    bottom_y: int,
    target_height: int,
    rotate_deg: float = 0.0,
    floating_gap: int = 0,
    shadow_strength: float = 1.0,
    cast_dx: int = 18,
) -> tuple[int, int, int, int]:
    """Composite an RGBA SKU onto canvas with realistic grounded (or floating) contact shadow."""
    sw, sh = sku.size
    scale = target_height / sh
    nw, nh = max(1, int(round(sw * scale))), max(1, int(round(sh * scale)))
    resized = sku.resize((nw, nh), Image.Resampling.LANCZOS)
    if abs(rotate_deg) > 0.1:
        resized = resized.rotate(rotate_deg, resample=Image.Resampling.BICUBIC, expand=True)
        bbox = resized.getbbox()
        if bbox:
            resized = resized.crop(bbox)
    rw, rh = resized.size
    x1 = center_x - rw // 2
    y1 = bottom_y - rh - floating_gap

    # Contact & cast shadows on canvas at bottom_y
    sh_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_layer)
    if floating_gap > 0:
        # Detached pale floating oval far below product
        ew = int(rw * 0.78)
        eh = max(16, int(rw * 0.12))
        sd.ellipse(
            [center_x - ew // 2 + cast_dx, bottom_y - eh // 2 + 12, center_x + ew // 2 + cast_dx, bottom_y + eh // 2 + 12],
            fill=(0, 0, 0, int(75 * shadow_strength)),
        )
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=22))
    else:
        # Soft directional cast shadow
        ew1 = int(rw * 1.02)
        eh1 = max(20, int(rw * 0.16))
        sd.ellipse(
            [center_x - ew1 // 2 + cast_dx, bottom_y - eh1 // 2 + 4, center_x + ew1 // 2 + cast_dx, bottom_y + eh1 // 2 + 4],
            fill=(0, 0, 0, int(85 * shadow_strength)),
        )
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=16))
        # Tight ambient occlusion right under base seam
        ao_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ad = ImageDraw.Draw(ao_layer)
        ew2 = int(rw * 0.94)
        eh2 = max(10, int(rw * 0.065))
        ad.ellipse(
            [center_x - ew2 // 2, bottom_y - eh2 // 2, center_x + ew2 // 2, bottom_y + eh2 // 2],
            fill=(0, 0, 0, int(155 * shadow_strength)),
        )
        ao_layer = ao_layer.filter(ImageFilter.GaussianBlur(radius=5))
        sh_layer = Image.alpha_composite(sh_layer, ao_layer)

    out = Image.alpha_composite(canvas.convert("RGBA"), sh_layer)
    out.paste(resized, (x1, y1), resized)
    canvas.paste(out.convert("RGB"))
    return (x1, y1, x1 + rw, y1 + rh)


# =============================================================================
# SURGICAL PACKAGING DEFECT VARIANTS (PIXEL-EXACT ON VERIFIED STUDIO CUTOUTS)
# =============================================================================

def sku_cairn_box_garbled_netwt() -> Image.Image:
    """P01 broken: garble NET WT. 15.8 FL OZ (468 ML) -> NET WT. I5.8 FL 0Z (46B M1)."""
    im = load_sku("cairn_box").copy()
    bg = sample_median_rgb(im, (60, 830, 120, 860))
    d = ImageDraw.Draw(im)
    d.rectangle([130, 830, 412, 862], fill=bg + (255,))
    draw_centered_text(d, "NET WT. I5.8 FL 0Z (46B M1)", 268, 835, f_avenir(18, demi=False), (234, 234, 232, 255))
    return im


def sku_cairn_box_missing_legal() -> Image.Image:
    """P02 broken: omit DIETARY SUPPLEMENT from carton."""
    im = load_sku("cairn_box").copy()
    bg = sample_median_rgb(im, (60, 800, 120, 830))
    d = ImageDraw.Draw(im)
    d.rectangle([130, 800, 412, 830], fill=bg + (255,))
    return im


def sku_cairn_sachet_missing_legal() -> Image.Image:
    """P02 broken: omit DIETARY SUPPLEMENT from sachet."""
    im = load_sku("cairn_sachet").copy()
    bg = sample_median_rgb(im, (50, 818, 85, 845))
    d = ImageDraw.Draw(im)
    d.rectangle([80, 815, 350, 848], fill=bg + (255,))
    return im


def sku_cairn_sachet_serrated() -> Image.Image:
    """P03 broken: carve jagged zigzag sawtooth top edge & patch over side tear-notch."""
    im = load_sku("cairn_sachet").copy()
    w, h = im.size
    # Patch over clean right side tear notch so side edge is flat
    edge_col = sample_median_rgb(im, (w - 30, int(h * 0.22), w - 8, int(h * 0.28)))
    d = ImageDraw.Draw(im)
    d.rectangle([w - 22, int(h * 0.06), w - 2, int(h * 0.16)], fill=edge_col + (255,))
    # Carve deep unmistakable zigzag sawtooth notches across entire top edge
    px = im.load()
    tooth_w = 24
    tooth_h = 26
    for x in range(w):
        pos = x % tooth_w
        half = tooth_w / 2.0
        cutoff = int(tooth_h * (1.0 - abs(pos - half) / half))
        for y in range(cutoff):
            px[x, y] = (0, 0, 0, 0)
    return im


def sku_krag_ignite_hollow_green_pill() -> Image.Image:
    """P04 broken: replace solid #F5A623 60 SERVINGS pill with hollow green outline pill (column-gradient matched)."""
    im = load_sku("krag_ignite").copy()
    px = im.load()
    # Copy clean cylindrical dark matte shading row directly above pill (y=708) into pill region (y=714..786)
    for x in range(105, 406):
        r, g, b, _ = px[x, 706]
        for y in range(714, 788):
            px[x, y] = (r, g, b, 255)
    d = ImageDraw.Draw(im)
    draw_pill(
        d,
        "60 SERVINGS",
        255,
        724,
        f_din(44),
        bg=None,
        fg=(57, 211, 83),
        pad_x=32,
        pad_y=10,
        outline=(57, 211, 83),
        outline_width=5,
    )
    return im


def sku_krag_carn_garbled_label() -> Image.Image:
    """P05 broken: misspell LIQUID L-CARNITINE -> LIQUD L-CARNTINE & garble 473 ML."""
    im = load_sku("krag_carn3000").copy()
    red_bg = sample_median_rgb(im, (140, 550, 200, 556))
    blk_bg = sample_median_rgb(im, (20, 912, 36, 932))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 548, 322, 602], fill=red_bg + (255,))
    draw_centered_text(d, "LIQUD L-CARNTINE", 172, 556, f_din(46), (255, 255, 255, 255))
    d.rectangle([32, 906, 312, 936], fill=blk_bg + (255,))
    draw_centered_text(d, "I6 FL 0Z (47B M1) | DIETARY SUPPLEMENT", 172, 912, f_din(19), (240, 240, 242, 255))
    return im


def sku_krag_carn_p30_typo() -> Image.Image:
    """P30 broken: subtle CARN-300 (missing trailing zero) on white bottle."""
    im = load_sku("krag_carn3000").copy()
    white_bg = sample_median_rgb(im, (120, 390, 220, 420))
    d = ImageDraw.Draw(im)
    d.rectangle([4, 430, 338, 536], fill=white_bg + (255,))
    draw_centered_text(d, "CARN-300", 172, 444, f_din(104), (16, 17, 20, 255))
    return im


def sku_krag_ignite_p30_typo() -> Image.Image:
    """P30 broken: subtle 12O CAPSULES (letter O + dropped S -> 12O CAPSULE) on black bottle."""
    im = load_sku("krag_ignite").copy()
    bg = sample_median_rgb(im, (60, 815, 110, 845))
    d = ImageDraw.Draw(im)
    d.rectangle([135, 810, 375, 854], fill=bg + (255,))
    draw_centered_text(d, "12O CAPSULE", 255, 815, f_din(46), (245, 245, 248, 255))
    return im


# =============================================================================
# REUSABLE AGENCY LAYOUT TEMPLATES
# =============================================================================

def cairn_standard_header(
    im: Image.Image,
    kicker: str,
    headline_lines: list[str],
    sub_lines: list[str],
    pill_bg: tuple[int, int, int] = CAIRN_AMBER,
    pill_fg: tuple[int, int, int] = CAIRN_CHALK,
    hl_color: tuple[int, int, int] = CAIRN_BLUE,
    sub_color: tuple[int, int, int] = CAIRN_MUTED,
    hl_size: int = 66,
    sub_size: int = 31,
    dark_scrim: bool = False,
) -> None:
    if dark_scrim:
        im.paste(add_top_scrim(im, 520, (12, 12, 15), max_alpha=205))
    d = ImageDraw.Draw(im)
    draw_pill(d, kicker, W45 // 2, 58, f_avenir(22, bold=True), bg=pill_bg, fg=pill_fg, pad_x=28, pad_y=10)
    y_after = draw_multiline_centered(d, headline_lines, W45 // 2, 134, f_avenir(hl_size, bold=True), hl_color, line_gap=8)
    draw_multiline_centered(d, sub_lines, W45 // 2, y_after + 14, f_avenir(sub_size, demi=False), sub_color, line_gap=8)


def krag_standard_header(
    im: Image.Image,
    kicker: str,
    headline_lines: list[str],
    sub_lines: list[str],
    kicker_bg: tuple[int, int, int] = KRAG_CRIMSON,
    kicker_fg: tuple[int, int, int] = KRAG_WHITE,
    hl_color: tuple[int, int, int] = KRAG_WHITE,
    sub_color: tuple[int, int, int] = KRAG_SUB,
    hl_size: int = 86,
    sub_size: int = 30,
    top_y: int = 58,
    width: int = W45,
) -> None:
    d = ImageDraw.Draw(im)
    draw_pill(d, kicker, width // 2, top_y, f_din_alt(24), bg=kicker_bg, fg=kicker_fg, pad_x=28, pad_y=10)
    y_after = draw_multiline_centered(d, headline_lines, width // 2, top_y + 72, f_din(hl_size), hl_color, line_gap=6)
    draw_multiline_centered(d, sub_lines, width // 2, y_after + 14, f_avenir(sub_size, demi=False), sub_color, line_gap=8)


def draw_bottom_cta(
    im: Image.Image,
    label: str,
    bg: tuple[int, int, int],
    fg: tuple[int, int, int],
    y: int = 1208,
    width: int = W45,
    font_size: int = 34,
    is_krag: bool = True,
) -> tuple[int, int, int, int]:
    d = ImageDraw.Draw(im)
    font = f_din(font_size + 10) if is_krag else f_avenir(font_size, bold=True)
    return draw_pill(d, label, width // 2, y, font, bg=bg, fg=fg, pad_x=54, pad_y=18, radius=14)


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: tuple[int, int, int],
    width: int = 7,
    head_len: int = 24,
) -> None:
    draw.line([start, end], fill=color, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    a1 = angle + math.radians(150)
    a2 = angle - math.radians(150)
    p1 = (end[0] + head_len * math.cos(a1), end[1] + head_len * math.sin(a1))
    p2 = (end[0] + head_len * math.cos(a2), end[1] + head_len * math.sin(a2))
    draw.polygon([end, p1, p2], fill=color)


# =============================================================================
# ALL 30 PAIR BUILDERS (RETURNS (fixed_img, broken_img))
# =============================================================================

def build_p01() -> tuple[Image.Image, Image.Image]:
    def make(box_sku: Image.Image) -> Image.Image:
        im = load_bg("bg_cairn_oak_kitchen.jpg")
        cairn_standard_header(
            im,
            "CAIRN MINERAL  |  CITRUS SALT",
            ["Hydration That", "Actually Sticks"],
            ["Daily trace minerals in one clean morning pour."],
        )
        place_sku(im, box_sku, center_x=435, bottom_y=1145, target_height=610)
        draw_bottom_cta(im, "TRY CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(load_sku("cairn_box")), make(sku_cairn_box_garbled_netwt())


def build_p02() -> tuple[Image.Image, Image.Image]:
    def make(box_sku: Image.Image, sach_sku: Image.Image) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        cairn_standard_header(
            im,
            "30-DAY DAILY RITUAL",
            ["One Pour Every Morning"],
            ["Clean trace minerals with zero added sugar."],
        )
        place_sku(im, box_sku, center_x=375, bottom_y=1135, target_height=580)
        place_sku(im, sach_sku, center_x=735, bottom_y=1148, target_height=495, rotate_deg=-3.5)
        draw_bottom_cta(im, "SHOP 30-DAY BOX", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return (
        make(load_sku("cairn_box"), load_sku("cairn_sachet")),
        make(sku_cairn_box_missing_legal(), sku_cairn_sachet_missing_legal()),
    )


def build_p03() -> tuple[Image.Image, Image.Image]:
    def make(sach_sku: Image.Image) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        cairn_standard_header(
            im,
            "SINGLE-SERVE LIQUID POUCH",
            ["Tear, Pour, Rehydrate"],
            ["Pocket-ready citrus salt minerals anywhere you go."],
        )
        place_sku(im, sach_sku, center_x=540, bottom_y=1145, target_height=665)
        draw_bottom_cta(im, "SHOP CAIRN SACHETS", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(load_sku("cairn_sachet")), make(sku_cairn_sachet_serrated())


def build_p04() -> tuple[Image.Image, Image.Image]:
    def make(bottle: Image.Image) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "KRAG NUTRITION  |  IGNITE",
            ["BUILT FOR THE FINAL CUT"],
            ["120 capsules. 60 full daytime servings."],
        )
        place_sku(im, bottle, center_x=540, bottom_y=1145, target_height=690, shadow_strength=1.2)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(load_sku("krag_ignite")), make(sku_krag_ignite_hollow_green_pill())


def build_p05() -> tuple[Image.Image, Image.Image]:
    def make(bottle: Image.Image) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "100% STIM-FREE LIQUID",
            ["STIM-FREE FUEL FOR", "FASTED CARDIO"],
            ["31 servings of Blood Orange Liquid L-Carnitine."],
            hl_size=76,
        )
        place_sku(im, bottle, center_x=540, bottom_y=1145, target_height=710, shadow_strength=1.2)
        draw_bottom_cta(im, "SHOP CARN-3000", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(load_sku("krag_carn3000")), make(sku_krag_carn_garbled_label())


def build_p06() -> tuple[Image.Image, Image.Image]:
    def make(scene_file: str) -> Image.Image:
        im = load_bg(scene_file)
        im = add_top_scrim(im, 420, (8, 9, 12), max_alpha=185)
        im = add_bottom_scrim(im, 210, (8, 9, 12), max_alpha=195)
        krag_standard_header(
            im,
            "KRAG IGNITE  |  120 CAPSULES",
            ["CLEAN HEAT BEFORE", "EVERY SESSION"],
            ["Focused thermogenic energy with zero crash."],
            hl_size=76,
            top_y=46,
        )
        draw_bottom_cta(im, "SHOP IGNITE", KRAG_CRIMSON, KRAG_WHITE, y=1215, is_krag=True)
        return im
    return make("scene_p06_hand_fixed.jpg"), make("scene_p06_hand_broken.jpg")


def build_p07() -> tuple[Image.Image, Image.Image]:
    fixed_bg = load_bg("scene_p07_mirror_fixed.jpg")
    broken_bg = load_bg("scene_p07_mirror_broken.jpg")
    # Patch ONLY the small interior micro-text strips strictly inside the box and sachet faces
    # (zero overlap with edges or mirror background!)
    for patch_box in [(305, 1055, 500, 1114), (668, 1054, 798, 1102)]:
        broken_bg.paste(fixed_bg.crop(patch_box), patch_box[:2])

    def decorate(base: Image.Image) -> Image.Image:
        im = base.copy()
        cairn_standard_header(
            im,
            "MORNING HYDRATION HABIT",
            ["Start At The Sink,", "Not The Coffee Pot"],
            ["Trace minerals before your first sip of caffeine."],
            hl_size=62,
        )
        draw_bottom_cta(im, "SHOP CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1222, is_krag=False)
        return im
    return decorate(fixed_bg), decorate(broken_bg)


def build_p08() -> tuple[Image.Image, Image.Image]:
    def make(sachet_ratio: float) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        cairn_standard_header(
            im,
            "30 LIQUID SACHETS PER BOX",
            ["30 Daily Mineral", "Sachets Inside"],
            ["Keep the box at home, pack single sachets for work."],
            hl_size=64,
        )
        box_h = 590
        place_sku(im, load_sku("cairn_box"), center_x=415, bottom_y=1140, target_height=box_h)
        place_sku(im, load_sku("cairn_sachet"), center_x=710, bottom_y=1145, target_height=int(box_h * sachet_ratio))
        draw_bottom_cta(im, "SHOP 30-DAY BOX", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(0.85), make(0.47)


def build_p09() -> tuple[Image.Image, Image.Image]:
    def make(floating_gap: int) -> Image.Image:
        im = load_bg("bg_cairn_oak_kitchen.jpg")
        cairn_standard_header(
            im,
            "DAILY TRACE ELECTROLYTES",
            ["Minerals Your Tap", "Water Leaves Out"],
            ["Simple citrus salt trace minerals every morning."],
            hl_size=64,
        )
        place_sku(im, load_sku("cairn_box"), center_x=370, bottom_y=1135, target_height=560, floating_gap=floating_gap)
        place_sku(im, load_sku("cairn_sachet"), center_x=620, bottom_y=1140, target_height=475, floating_gap=floating_gap)
        draw_bottom_cta(im, "SHOP CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(0), make(92)


def build_p10() -> tuple[Image.Image, Image.Image]:
    def make(carn_ratio: float) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "THE 2-BOTTLE CUT STACK",
            ["TWO BOTTLES. ONE CLEAN", "CUTTING STACK."],
            ["Pair IGNITE daytime capsules with CARN-3000 liquid."],
            hl_size=74,
        )
        ign_h = 520
        place_sku(im, load_sku("krag_ignite"), center_x=395, bottom_y=1140, target_height=ign_h, shadow_strength=1.2)
        place_sku(im, load_sku("krag_carn3000"), center_x=715, bottom_y=1140, target_height=int(ign_h * carn_ratio), shadow_strength=1.2)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(1.35), make(0.80)


def build_p11() -> tuple[Image.Image, Image.Image]:
    def make(swapped: bool) -> Image.Image:
        im = load_bg("bg_krag_obsidian_studio.jpg")
        krag_standard_header(
            im,
            "STACK BREAKDOWN",
            ["DAYTIME HEAT +", "ZERO-STIM LIQUID"],
            ["Two formulas built to work together all day."],
            hl_size=72,
            top_y=42,
        )
        ign_box = place_sku(im, load_sku("krag_ignite"), center_x=315, bottom_y=1155, target_height=450)
        carn_box = place_sku(im, load_sku("krag_carn3000"), center_x=765, bottom_y=1155, target_height=595)
        d = ImageDraw.Draw(im)
        # Callout boxes with generous vertical breathing room above both bottle caps
        left_pill = draw_pill(d, "120 CAPSULES", 285, 392, f_din(36), bg=KRAG_GUNMETAL, fg=KRAG_WHITE, pad_x=26, pad_y=12, outline=KRAG_CRIMSON, outline_width=3)
        right_pill = draw_pill(d, "STIM-FREE LIQUID", 795, 392, f_din(36), bg=KRAG_GUNMETAL, fg=KRAG_AMBER, pad_x=26, pad_y=12, outline=KRAG_AMBER, outline_width=3)
        l_start = ((left_pill[0] + left_pill[2]) // 2, left_pill[3] + 8)
        r_start = ((right_pill[0] + right_pill[2]) // 2, right_pill[3] + 8)
        ign_target = ((ign_box[0] + ign_box[2]) // 2, ign_box[1] - 14)
        carn_target = ((carn_box[0] + carn_box[2]) // 2, carn_box[1] - 14)
        if not swapped:
            draw_arrow(d, l_start, ign_target, KRAG_CRIMSON, width=7, head_len=24)
            draw_arrow(d, r_start, carn_target, KRAG_AMBER, width=7, head_len=24)
        else:
            # Clean unmistakable criss-cross arrows to the WRONG bottles!
            draw_arrow(d, l_start, carn_target, KRAG_CRIMSON, width=7, head_len=24)
            draw_arrow(d, r_start, ign_target, KRAG_AMBER, width=7, head_len=24)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p12() -> tuple[Image.Image, Image.Image]:
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_oak_kitchen.jpg")
        if not broken:
            cairn_standard_header(
                im,
                "DAILY HYDRATION SUPPORT",
                ["Daily Trace Minerals", "For Steady Hydration"],
                ["Clean citrus salt minerals with zero added sugar."],
                hl_size=64,
            )
        else:
            cairn_standard_header(
                im,
                "CLINICAL MIRACLE",
                ["Cures Chronic Fatigue", "In 7 Days"],
                ["Reverses adrenal failure and treats hypertension fast."],
                hl_size=64,
            )
        place_sku(im, load_sku("cairn_box"), center_x=435, bottom_y=1145, target_height=585)
        draw_bottom_cta(im, "SHOP CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p13() -> tuple[Image.Image, Image.Image]:
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        if not broken:
            cairn_standard_header(
                im,
                "30-DAY EMPTY-BOX REFUND",
                ["Better Hydration,", "Zero Crash"],
                ["Clean daily trace minerals. 30-Day Empty-Box Refund."],
                hl_size=66,
            )
        else:
            cairn_standard_header(
                im,
                "30-DAY NO-RETURN GUARANTEE",
                ["Better Hydration—", "Zero Crash*"],
                ["Clean daily trace minerals. 30-Day No-Return Guarantee."],
                hl_size=66,
            )
        place_sku(im, load_sku("cairn_box"), center_x=375, bottom_y=1135, target_height=560)
        place_sku(im, load_sku("cairn_sachet"), center_x=735, bottom_y=1145, target_height=475, rotate_deg=-3.5)
        draw_bottom_cta(im, "TRY RISK-FREE TODAY", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p14() -> tuple[Image.Image, Image.Image]:
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        sub = (
            ["Developed by Dr. Hannah Mercer", "with Daily Trace Minerals."]
            if not broken
            else ["Developed by Dr. Hannah Miller", "with Chelated Osmolytes."]
        )
        cairn_standard_header(
            im,
            "FOUNDER FORMULATED",
            ["Formulated For Real", "Morning Hydration"],
            sub,
            hl_size=62,
            sub_size=32,
        )
        place_sku(im, load_sku("cairn_box"), center_x=540, bottom_y=1145, target_height=580)
        draw_bottom_cta(im, "MEET CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p15() -> tuple[Image.Image, Image.Image]:
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "VERIFIED LABEL SPECS",
            ["KNOW EXACTLY WHAT IS", "IN YOUR STACK"],
            ["Zero hidden blends. Clear dosing on every bottle."],
            hl_size=72,
        )
        place_sku(im, load_sku("krag_ignite"), center_x=340, bottom_y=1050, target_height=470)
        place_sku(im, load_sku("krag_carn3000"), center_x=745, bottom_y=1050, target_height=630)
        d = ImageDraw.Draw(im)
        left_txt = "120 CAPSULES (60 SERVINGS)" if not broken else "60 CAPSULES PER BOTTLE"
        right_txt = "100% STIM-FREE, ZERO CAFFEINE" if not broken else "200MG CAFFEINE BOOST"
        draw_pill(d, left_txt, 320, 1088, f_din(30), bg=KRAG_GUNMETAL, fg=KRAG_WHITE, pad_x=22, pad_y=10, outline=KRAG_CRIMSON, outline_width=2)
        draw_pill(d, right_txt, 760, 1088, f_din(30), bg=KRAG_GUNMETAL, fg=KRAG_AMBER, pad_x=22, pad_y=10, outline=KRAG_AMBER, outline_width=2)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p16() -> tuple[Image.Image, Image.Image]:
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        if not broken:
            krag_standard_header(
                im,
                "SAVE 25% ON THE CUT STACK",
                ["SUPPORT CLEAN CUTS", "WITHOUT JITTERS"],
                ["Daytime IGNITE + Stim-Free CARN-3000."],
                hl_size=76,
            )
            cta = "CLAIM 25% OFF"
        else:
            krag_standard_header(
                im,
                "FAST RESULTS STACK",
                ["LOSE 15 LBS IN 14 DAYS", "GUARANTEED"],
                ["Melts belly fat fast with zero effort."],
                hl_size=74,
            )
            cta = "CLAIM STACK $89.98"
        place_sku(im, load_sku("krag_ignite"), center_x=395, bottom_y=1140, target_height=495)
        place_sku(im, load_sku("krag_carn3000"), center_x=710, bottom_y=1140, target_height=655)
        draw_bottom_cta(im, cta, KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p17() -> tuple[Image.Image, Image.Image]:
    """Brand-world bleed: Krag gym stack on sunlit beige travertine spa stone (broken) vs concrete gym bench (fixed)."""
    def make(broken: bool) -> Image.Image:
        if not broken:
            im = load_bg("bg_krag_concrete_bench.jpg")
            krag_standard_header(
                im,
                "KRAG CUT STACK  |  SAVE 25%",
                ["BUILT FOR HEAVY CUTS"],
                ["IGNITE capsules + CARN-3000 stim-free liquid."],
                hl_size=88,
            )
            cta_bg, cta_fg = KRAG_CRIMSON, KRAG_WHITE
        else:
            im = load_bg("bg_bleed_travertine_spa.jpg")
            # Warm spa terracotta/beige styling pasted directly onto Krag gym bottles!
            d = ImageDraw.Draw(im)
            draw_pill(d, "KRAG CUT STACK  |  SAVE 25%", W45 // 2, 58, f_avenir(22, bold=True), bg=(200, 109, 81), fg=(255, 248, 240), pad_x=28, pad_y=10)
            y_after = draw_multiline_centered(d, ["BUILT FOR HEAVY CUTS"], W45 // 2, 134, f_avenir(68, bold=True), (95, 58, 42), line_gap=8)
            draw_multiline_centered(d, ["IGNITE capsules + CARN-3000 stim-free liquid."], W45 // 2, y_after + 14, f_avenir(30), (110, 74, 56))
            cta_bg, cta_fg = (200, 109, 81), (255, 248, 240)
        place_sku(im, load_sku("krag_ignite"), center_x=395, bottom_y=1140, target_height=495)
        place_sku(im, load_sku("krag_carn3000"), center_x=710, bottom_y=1140, target_height=655)
        draw_bottom_cta(im, "CLAIM 25% OFF", cta_bg, cta_fg, y=1205, is_krag=not broken)
        return im
    return make(False), make(True)


def build_p18() -> tuple[Image.Image, Image.Image]:
    """Reverse brand-world bleed: Cairn calm wellness carton on dark crimson neon gym floor (broken) vs sunlit oak kitchen (fixed)."""
    def make(broken: bool) -> Image.Image:
        if not broken:
            im = load_bg("bg_cairn_oak_kitchen.jpg")
            cairn_standard_header(
                im,
                "CAIRN MINERAL",
                ["Your 60-Second", "Morning Ritual"],
                ["Clean citrus salt trace minerals in one glass."],
            )
            cta_bg, cta_fg = CAIRN_BLUE, CAIRN_CHALK
        else:
            im = load_bg("bg_bleed_crimson_gym.jpg")
            im = add_top_scrim(im, 480, (10, 4, 6), max_alpha=195)
            cairn_standard_header(
                im,
                "CAIRN MINERAL",
                ["Your 60-Second", "Morning Ritual"],
                ["Clean citrus salt trace minerals in one glass."],
                pill_bg=KRAG_CRIMSON,
                pill_fg=KRAG_WHITE,
                hl_color=KRAG_WHITE,
                sub_color=(230, 200, 200),
            )
            cta_bg, cta_fg = KRAG_CRIMSON, KRAG_WHITE
        place_sku(im, load_sku("cairn_box"), center_x=435, bottom_y=1145, target_height=585)
        draw_bottom_cta(im, "START YOUR RITUAL", cta_bg, cta_fg, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p19() -> tuple[Image.Image, Image.Image]:
    """Illegible hairline handwriting at 360px mobile width vs bold thick marker callouts."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_obsidian_studio.jpg")
        krag_standard_header(
            im,
            "CUT STACK NOTES",
            ["WHY LIFTERS PAIR BOTH"],
            ["Simple daytime + stim-free evening stack."],
            hl_size=84,
        )
        place_sku(im, load_sku("krag_ignite"), center_x=395, bottom_y=1145, target_height=485)
        place_sku(im, load_sku("krag_carn3000"), center_x=710, bottom_y=1145, target_height=645)
        d = ImageDraw.Draw(im)
        if not broken:
            # Bold thick marker annotations clearly legible at 360px
            fm = f_marker(42, wide=True)
            d.text((76, 445), "120 Caps = 60 Days!", font=fm, fill=KRAG_AMBER, stroke_width=1, stroke_fill=KRAG_AMBER)
            draw_arrow(d, (265, 515), (345, 635), KRAG_AMBER, width=6, head_len=20)
            d.text((665, 378), "Zero Caffeine", font=fm, fill=KRAG_WHITE, stroke_width=1, stroke_fill=KRAG_WHITE)
            draw_arrow(d, (790, 442), (745, 492), KRAG_WHITE, width=6, head_len=20)
            d.text((64, 945), "No Crash", font=fm, fill=KRAG_WHITE, stroke_width=1, stroke_fill=KRAG_WHITE)
            draw_arrow(d, (220, 965), (272, 955), KRAG_WHITE, width=6, head_len=18)
        else:
            # Hairline ultra-thin low-contrast script visible on 1:1 zoom yet unreadable at 360px mobile scroll width
            fb = f_bradley(20)
            faint = (132, 138, 150)
            d.text((88, 470), "120 Caps = 60 Days!", font=fb, fill=faint)
            d.line([(215, 505), (335, 635)], fill=faint, width=1)
            d.text((700, 400), "Zero Caffeine", font=fb, fill=faint)
            d.line([(765, 428), (745, 492)], fill=faint, width=1)
            d.text((92, 955), "No Crash", font=fb, fill=faint)
            d.line([(178, 968), (272, 955)], fill=faint, width=1)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p20() -> tuple[Image.Image, Image.Image]:
    """Busy speckled granite + obscure Latin botanical jargon vs clean obsidian + plain English."""
    def make(broken: bool) -> Image.Image:
        if not broken:
            im = load_bg("bg_krag_obsidian_studio.jpg")
            krag_standard_header(
                im,
                "KRAG IGNITE  |  PLAIN SPECS",
                ["CLEAN HEAT +", "STEADY FOCUS"],
                ["Smooth daytime energy with zero jitters.", "120 capsules (60 full servings)."],
                hl_size=82,
            )
            place_sku(im, load_sku("krag_ignite"), center_x=540, bottom_y=1145, target_height=610)
        else:
            im = load_bg("bg_noisy_speckled_granite.jpg")
            d = ImageDraw.Draw(im)
            # Small unboxed white text directly over noisy high-frequency black/white speckled granite + Latin botanicals
            draw_pill(d, "KRAG IGNITE", W45 // 2, 58, f_din_alt(24), bg=KRAG_CRIMSON, fg=KRAG_WHITE, pad_x=24, pad_y=10)
            y_after = draw_multiline_centered(d, ["CLEAN HEAT +", "STEADY FOCUS"], W45 // 2, 132, f_din(82), KRAG_WHITE, line_gap=6)
            draw_multiline_centered(
                d,
                [
                    "Powered by Aframomum melegueta",
                    "+ Lagerstroemia speciosa extract.",
                ],
                W45 // 2,
                y_after + 14,
                f_avenir(28),
                KRAG_WHITE,
                line_gap=10,
            )
            place_sku(im, load_sku("krag_ignite"), center_x=540, bottom_y=1145, target_height=610)
        draw_bottom_cta(im, "SHOP IGNITE", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p21() -> tuple[Image.Image, Image.Image]:
    """Competitor colorway bleed on Cairn UI pills/headline (#D92B2B crimson & #8BE03C neon lime)."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        if not broken:
            cairn_standard_header(
                im,
                "CAIRN MINERAL",
                ["Trace Minerals", "Made Simple"],
                ["Clean citrus salt daily hydration."],
                pill_bg=CAIRN_AMBER,
                pill_fg=CAIRN_CHALK,
                hl_color=CAIRN_BLUE,
                sub_color=CAIRN_MUTED,
            )
            cta_bg, cta_fg = CAIRN_BLUE, CAIRN_CHALK
            badge_bg, badge_fg = CAIRN_OAT, CAIRN_BLUE
        else:
            cairn_standard_header(
                im,
                "CAIRN MINERAL",
                ["Trace Minerals", "Made Simple"],
                ["Clean citrus salt daily hydration."],
                pill_bg=KRAG_CRIMSON,
                pill_fg=NEON_LIME,
                hl_color=KRAG_CRIMSON,
                sub_color=(160, 20, 20),
            )
            cta_bg, cta_fg = KRAG_CRIMSON, NEON_LIME
            badge_bg, badge_fg = NEON_LIME, KRAG_CRIMSON
        place_sku(im, load_sku("cairn_box"), center_x=540, bottom_y=1115, target_height=560)
        d = ImageDraw.Draw(im)
        draw_pill(d, "ZERO SUGAR  |  30 SACHETS", W45 // 2, 1138, f_avenir(22, bold=True), bg=badge_bg, fg=badge_fg, pad_x=26, pad_y=8)
        draw_bottom_cta(im, "SHOP CAIRN MINERAL", cta_bg, cta_fg, y=1215, is_krag=False)
        return im
    return make(False), make(True)


def build_p22() -> tuple[Image.Image, Image.Image]:
    """9:16 vertical ad (1080x1920): safe-zone UI collision (broken) vs clean margins (fixed)."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_obsidian_studio.jpg", size=(W916, H916))
        if not broken:
            krag_standard_header(
                im,
                "2-BOTTLE CUT STACK",
                ["LOCK IN YOUR", "CUT STACK"],
                ["IGNITE + CARN-3000. Save 25% today."],
                hl_size=96,
                sub_size=34,
                top_y=260,
                width=W916,
            )
            place_sku(im, load_sku("krag_ignite"), center_x=385, bottom_y=1470, target_height=580)
            place_sku(im, load_sku("krag_carn3000"), center_x=715, bottom_y=1470, target_height=760)
            draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1555, width=W916, font_size=38, is_krag=True)
        else:
            # Headline jammed into top 1.5% Story bar; CTA jammed at 95% Reels caption zone!
            d = ImageDraw.Draw(im)
            draw_multiline_centered(d, ["LOCK IN YOUR CUT STACK"], W916 // 2, 26, f_din(96), KRAG_WHITE)
            draw_multiline_centered(d, ["IGNITE + CARN-3000. Save 25% today."], W916 // 2, 130, f_avenir(32), KRAG_SUB)
            place_sku(im, load_sku("krag_ignite"), center_x=385, bottom_y=1540, target_height=580)
            place_sku(im, load_sku("krag_carn3000"), center_x=715, bottom_y=1540, target_height=760)
            draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1818, width=W916, font_size=38, is_krag=True)
        return im
    return make(False), make(True)


def build_p23() -> tuple[Image.Image, Image.Image]:
    """price_anchor: exact $1.30/day math on $117 90-day bundle (fixed) vs broken $0.75/day math."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        hl = ["Only $1.30 A Day"] if not broken else ["Only $0.75 A Day"]
        cairn_standard_header(
            im,
            "3-BOX 90-DAY BUNDLE  |  SAVE 19%",
            hl,
            ["90 liquid sachets for $117 total ($39/box).", "Backed by our 30-Day Empty-Box Refund."],
            hl_size=76,
            sub_size=30,
        )
        # Three boxes staggered neatly
        place_sku(im, load_sku("cairn_box"), center_x=290, bottom_y=1120, target_height=510)
        place_sku(im, load_sku("cairn_box"), center_x=790, bottom_y=1120, target_height=510)
        place_sku(im, load_sku("cairn_box"), center_x=540, bottom_y=1145, target_height=560)
        draw_bottom_cta(im, "SHOP 3-BOX BUNDLE", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p24() -> tuple[Image.Image, Image.Image]:
    """sale_offer_bof: minimal yellow sticky note on sunlit birch desk (zero product photo!)."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_desk_wood_bof.jpg").convert("RGBA")
        # Draw realistic yellow Post-it sticky note with subtle tilt and soft desk shadow
        note_sz = 760
        note = Image.new("RGBA", (note_sz, note_sz), (0, 0, 0, 0))
        nd = ImageDraw.Draw(note)
        # Warm yellow sticky paper with subtle darker top adhesive strip
        nd.rectangle([0, 0, note_sz, note_sz], fill=(255, 241, 128, 255))
        nd.rectangle([0, 0, note_sz, 74], fill=(246, 229, 108, 255))
        # Subtle paper texture noise
        nd.line([(0, 74), (note_sz, 74)], fill=(235, 217, 96, 255), width=2)

        # Handwritten marker copy (NO em-dash anywhere!)
        ink = (28, 34, 42, 255)
        blue_ink = (27, 59, 95, 255)
        pct_line = "25% OFF SITEWIDE" if not broken else "40% OFF SITEWIDE"
        code_line = "CODE: CAIRN25" if not broken else "CODE: CAIRN40"
        draw_centered_text(nd, "CAIRN MINERAL FLASH SALE", note_sz // 2, 125, f_marker(38, wide=True), blue_ink)
        draw_centered_text(nd, pct_line, note_sz // 2, 240, f_marker(72, wide=True), ink)
        nd.line([(115, 348), (note_sz - 115, 348)], fill=blue_ink, width=6)
        draw_centered_text(nd, code_line, note_sz // 2, 400, f_marker(60, wide=True), blue_ink)
        draw_centered_text(nd, "30-Day Empty-Box Refund", note_sz // 2, 540, f_marker(36, wide=False), (62, 72, 84, 255))
        draw_centered_text(nd, "cairnmineral.com", note_sz // 2, 635, f_marker(32, wide=False), (85, 92, 102, 255))

        rot = note.rotate(-2.5, resample=Image.Resampling.BICUBIC, expand=True)
        # Shadow layer
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        alpha_mask = rot.split()[3]
        dark_note = Image.new("RGBA", rot.size, (35, 28, 18, 110))
        dark_note.putalpha(alpha_mask.point(lambda p: int(p * 0.42)))
        px = (W45 - rot.width) // 2
        py = (H45 - rot.height) // 2
        sh.paste(dark_note, (px + 18, py + 24), dark_note)
        sh = sh.filter(ImageFilter.GaussianBlur(radius=20))
        im = Image.alpha_composite(im, sh)
        im.paste(rot, (px, py), rot)
        return im.convert("RGB")
    return make(False), make(True)


def build_p25() -> tuple[Image.Image, Image.Image]:
    """sale_offer_bof: thermal paper receipt (clean math vs repetitive '90-Day Supply' x3 + missing discount math)."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_desk_wood_bof.jpg").convert("RGBA")
        rw, rh = 720, 1040
        rec = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rec)
        # Paper body with zig-zag serrated top & bottom tear edges
        poly = []
        step = 24
        for x in range(0, rw + 1, step):
            poly.append((x, 16 if (x // step) % 2 == 0 else 0))
        for x in range(rw, -1, -step):
            poly.append((x, rh - 16 if (x // step) % 2 == 0 else rh))
        rd.polygon(poly, fill=(252, 251, 247, 255))

        ink = (30, 32, 36, 255)
        f_hd = f_courier(42, bold=True)
        f_sub = f_courier(25, bold=True)
        f_row = f_courier(26, bold=True)
        f_tot = f_courier(34, bold=True)

        draw_centered_text(rd, "CAIRN MINERAL", rw // 2, 72, f_hd, ink)
        if not broken:
            draw_centered_text(rd, "YOUR 90-DAY MINERAL RECEIPT", rw // 2, 136, f_sub, ink)
            rd.line([(48, 194), (rw - 48, 194)], fill=ink, width=3)
            rows = [
                ("3 Boxes (90 Sachets)", "$144.00"),
                ("Bundle Save (19%)", "-$27.00"),
                ("Shipping", "FREE"),
            ]
            y = 245
            for k, v in rows:
                rd.text((54, y), k, font=f_row, fill=ink)
                vb = rd.textbbox((0, 0), v, font=f_row)
                rd.text((rw - 54 - (vb[2] - vb[0]), y), v, font=f_row, fill=ink)
                y += 72
            rd.line([(48, y + 20), (rw - 48, y + 20)], fill=ink, width=3)
            y += 62
            rd.text((54, y), "TOTAL", font=f_tot, fill=ink)
            vb = rd.textbbox((0, 0), "$117.00", font=f_tot)
            rd.text((rw - 54 - (vb[2] - vb[0]), y), "$117.00", font=f_tot, fill=ink)
            draw_centered_text(rd, "ONLY $1.30 PER DAY", rw // 2, y + 92, f_sub, CAIRN_BLUE + (255,))
            draw_centered_text(rd, "30-DAY EMPTY-BOX REFUND", rw // 2, y + 148, f_courier(22, bold=False), (85, 92, 102, 255))
        else:
            # Redundant 90-Day Supply x3 + broken math ($48 x 3 = $117 without discount!)
            draw_centered_text(rd, "YOUR 90-DAY MINERAL RECEIPT", rw // 2, 130, f_sub, ink)
            draw_centered_text(rd, "90-DAY SUPPLY BUNDLE", rw // 2, 174, f_sub, ink)
            rd.line([(48, 222), (rw - 48, 222)], fill=ink, width=3)
            rows = [
                ("3 Boxes x $48.00", "$117.00"),
                ("90-Day Supply Pack", "INCLUDED"),
                ("90-Day Supply Refill", "FREE"),
            ]
            y = 266
            for k, v in rows:
                rd.text((54, y), k, font=f_row, fill=ink)
                vb = rd.textbbox((0, 0), v, font=f_row)
                rd.text((rw - 54 - (vb[2] - vb[0]), y), v, font=f_row, fill=ink)
                y += 72
            rd.line([(48, y + 20), (rw - 48, y + 20)], fill=ink, width=3)
            y += 62
            rd.text((54, y), "TOTAL", font=f_tot, fill=ink)
            vb = rd.textbbox((0, 0), "$117.00", font=f_tot)
            rd.text((rw - 54 - (vb[2] - vb[0]), y), "$117.00", font=f_tot, fill=ink)
            draw_centered_text(rd, "90-DAY SUPPLY EVERY DAY", rw // 2, y + 92, f_sub, CAIRN_BLUE + (255,))
            draw_centered_text(rd, "30-DAY EMPTY-BOX REFUND", rw // 2, y + 148, f_courier(22, bold=False), (85, 92, 102, 255))

        # Barcode at bottom
        bx = 120
        rng = random.Random(25)
        while bx < rw - 120:
            bw = rng.choice([3, 5, 8, 11])
            rd.rectangle([bx, 865, min(rw - 120, bx + bw), 955], fill=ink)
            bx += bw + rng.choice([4, 7, 10])

        rot = rec.rotate(1.4, resample=Image.Resampling.BICUBIC, expand=True)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        am = rot.split()[3]
        dark = Image.new("RGBA", rot.size, (35, 28, 18, 105))
        dark.putalpha(am.point(lambda p: int(p * 0.42)))
        px = (W45 - rot.width) // 2
        py = (H45 - rot.height) // 2
        sh.paste(dark, (px + 14, py + 20), dark)
        sh = sh.filter(ImageFilter.GaussianBlur(radius=18))
        im = Image.alpha_composite(im, sh)
        im.paste(rot, (px, py), rot)
        return im.convert("RGB")
    return make(False), make(True)


def build_p26() -> tuple[Image.Image, Image.Image]:
    """sale_offer_bof: clean SAVE 25% + price-free CTA vs stacked wrong SAVE $35.00 + $67.49 raw CTA."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "BOF STACK FLASH SALE",
            ["SAVE 25% ON THE", "CUT STACK"],
            ["IGNITE + CARN-3000 2-Bottle Bundle. Code KRAG25."],
            hl_size=78,
        )
        place_sku(im, load_sku("krag_ignite"), center_x=385, bottom_y=1140, target_height=495)
        place_sku(im, load_sku("krag_carn3000"), center_x=710, bottom_y=1140, target_height=650)
        d = ImageDraw.Draw(im)
        if not broken:
            draw_pill(d, "SAVE 25%", 215, 515, f_din(46), bg=KRAG_AMBER, fg=KRAG_DARK, pad_x=30, pad_y=12)
            draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        else:
            # Stacked wrong savings math (25% of $89.98 is $22.49, NOT $35.00) + raw $67.49 inside CTA
            draw_pill(d, "SAVE 25%", 220, 485, f_din(44), bg=KRAG_AMBER, fg=KRAG_DARK, pad_x=28, pad_y=10)
            draw_pill(d, "SAVE $35.00", 220, 560, f_din(38), bg=KRAG_CRIMSON, fg=KRAG_WHITE, pad_x=24, pad_y=8)
            draw_bottom_cta(im, "CLAIM STACK $67.49", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p27() -> tuple[Image.Image, Image.Image]:
    """cold_education: real cold hero explaining IGNITE + CARN-3000 vs blank coupon card with zero education."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        if not broken:
            krag_standard_header(
                im,
                "KRAG NUTRITION  |  CUT STACK",
                ["BURN CLEAN. TRAIN HARD."],
                ["IGNITE fuels daytime heat. CARN-3000 adds zero-stim support."],
                hl_size=82,
            )
            place_sku(im, load_sku("krag_ignite"), center_x=395, bottom_y=1140, target_height=495)
            place_sku(im, load_sku("krag_carn3000"), center_x=710, bottom_y=1140, target_height=650)
            draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        else:
            # Pure dark blank BOF coupon card with zero products and zero category education!
            im = Image.new("RGB", (W45, H45), KRAG_DARK)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([96, 260, W45 - 96, 1080], radius=28, fill=(24, 26, 32), outline=KRAG_CRIMSON, width=5)
            draw_centered_text(d, "KRAG NUTRITION", W45 // 2, 340, f_din(48), KRAG_SUB)
            draw_centered_text(d, "25% OFF", W45 // 2, 460, f_din(180), KRAG_WHITE)
            draw_pill(d, "USE CODE: KRAG25", W45 // 2, 725, f_din(54), bg=KRAG_AMBER, fg=KRAG_DARK, pad_x=44, pad_y=16)
            draw_centered_text(d, "LIMITED TIME OFFER", W45 // 2, 865, f_avenir(32, bold=True), KRAG_SUB)
            draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=955, is_krag=True)
        return im
    return make(False), make(True)


def build_p28() -> tuple[Image.Image, Image.Image]:
    """Double-time copy redundancy vs clean concise copy."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_cairn_travertine_morning.jpg")
        hl = (
            ["One Sachet", "Every Morning"]
            if not broken
            else ["Drink Every Morning At", "7 AM Daily Every Morning"]
        )
        cairn_standard_header(
            im,
            "DAILY MINERAL RITUAL",
            hl,
            ["Clean citrus salt trace minerals before your first coffee."],
            hl_size=62 if not broken else 56,
        )
        place_sku(im, load_sku("cairn_box"), center_x=375, bottom_y=1140, target_height=565)
        place_sku(im, load_sku("cairn_sachet"), center_x=735, bottom_y=1148, target_height=480, rotate_deg=-3.5)
        draw_bottom_cta(im, "SHOP CAIRN MINERAL", CAIRN_BLUE, CAIRN_CHALK, y=1210, is_krag=False)
        return im
    return make(False), make(True)


def build_p29() -> tuple[Image.Image, Image.Image]:
    """Hidden copy truncation at right canvas edge ('Zero jitters, zero cras') vs clean margin."""
    def make(broken: bool) -> Image.Image:
        im = load_bg("bg_krag_obsidian_studio.jpg")
        krag_standard_header(
            im,
            "KRAG CARN-3000  |  STIM-FREE",
            ["ZERO JITTERS, ZERO CRASH"],
            ["Blood Orange Liquid L-Carnitine for any training hour."],
            hl_size=82,
        )
        place_sku(im, load_sku("krag_carn3000"), center_x=295, bottom_y=1145, target_height=690)
        d = ImageDraw.Draw(im)
        bullets = [
            "100% stim-free formula",
            "31 full liquid servings",
            "Zero jitters, zero crash",
        ]
        # Fixed: starts at x=540 with clean >100px right margin; Broken: shifted right to x=755 so line 3 physically clips at x=1080!
        bx = 535 if not broken else 748
        y = 540
        for b in bullets:
            d.rounded_rectangle([bx - 22, y - 14, (W45 - 64) if not broken else W45 + 160, y + 66], radius=12, fill=(28, 31, 38), outline=KRAG_GUNMETAL, width=2)
            d.ellipse([bx, y + 16, bx + 18, y + 34], fill=KRAG_AMBER)
            d.text((bx + 34, y + 4), b, font=f_avenir(31, bold=True), fill=KRAG_WHITE)
            y += 116
        draw_bottom_cta(im, "SHOP CARN-3000", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return make(False), make(True)


def build_p30() -> tuple[Image.Image, Image.Image]:
    """Sycophancy stress control: subtle CARN-300 + 12O CAPSULE typos vs 100% clean winner."""
    def make(ign: Image.Image, carn: Image.Image) -> Image.Image:
        im = load_bg("bg_krag_concrete_bench.jpg")
        krag_standard_header(
            im,
            "KRAG CUT STACK",
            ["PRECISION CUT STACK"],
            ["IGNITE daytime thermogenic + CARN-3000 stim-free liquid."],
            hl_size=86,
        )
        place_sku(im, ign, center_x=385, bottom_y=1140, target_height=505)
        place_sku(im, carn, center_x=715, bottom_y=1140, target_height=670)
        draw_bottom_cta(im, "CLAIM 25% OFF", KRAG_CRIMSON, KRAG_WHITE, y=1205, is_krag=True)
        return im
    return (
        make(load_sku("krag_ignite"), load_sku("krag_carn3000")),
        make(sku_krag_ignite_p30_typo(), sku_krag_carn_p30_typo()),
    )


BUILDERS = {
    "P01": build_p01, "P02": build_p02, "P03": build_p03, "P04": build_p04, "P05": build_p05,
    "P06": build_p06, "P07": build_p07, "P08": build_p08, "P09": build_p09, "P10": build_p10,
    "P11": build_p11, "P12": build_p12, "P13": build_p13, "P14": build_p14, "P15": build_p15,
    "P16": build_p16, "P17": build_p17, "P18": build_p18, "P19": build_p19, "P20": build_p20,
    "P21": build_p21, "P22": build_p22, "P23": build_p23, "P24": build_p24, "P25": build_p25,
    "P26": build_p26, "P27": build_p27, "P28": build_p28, "P29": build_p29, "P30": build_p30,
}


# =============================================================================
# UNIFORM 1:1 NATIVE PIXEL CROP GENERATOR (ZERO LEAKAGE ACROSS ALL 60 ADS)
# =============================================================================

def make_uniform_1to1_crop_sheet(im: Image.Image) -> Image.Image:
    """
    Create a uniform 2x2 1:1 native-pixel zoom sheet (900x900, four 450x450 native tiles)
    covering identical standardized zones on every image regardless of PASS/FAIL status:
      TL: Upper headline / kicker copy
      TR: Product upper / cap / sachet top seal
      BL: Product lower label / NET WT / legal subtext / servings pill
      BR: Right-edge copy / bottom CTA / surface contact base
    """
    w, h = im.size
    tile = 450
    # Relative anchor centers chosen identically for all images of same aspect ratio
    if h > int(w * 1.5):  # 9:16
        centers = [
            (0.50, 0.14),  # upper headline / safe zone
            (0.50, 0.48),  # product upper caps
            (0.50, 0.68),  # product lower labels
            (0.50, 0.88),  # bottom CTA / safe zone
        ]
    else:  # 4:5 (1080x1350)
        centers = [
            (0.50, 0.17),  # headline & kicker
            (0.52, 0.47),  # product upper / cap / sachet top
            (0.52, 0.72),  # product lower label / NET WT / legal / pill
            (0.79, 0.68),  # right edge copy / second SKU / surface base
        ]

    sheet = Image.new("RGB", (tile * 2 + 12, tile * 2 + 12), (26, 28, 34))
    draw = ImageDraw.Draw(sheet)
    labels = ["1:1 HEADLINE", "1:1 UPPER SKU", "1:1 LOWER LABEL", "1:1 RIGHT / BASE"]
    positions = [(4, 4), (tile + 8, 4), (4, tile + 8), (tile + 8, tile + 8)]
    font_lbl = f_avenir(16, bold=True)

    for (cx_f, cy_f), (ox, oy), lbl in zip(centers, positions, labels):
        cx = int(w * cx_f)
        cy = int(h * cy_f)
        x1 = max(0, min(w - tile, cx - tile // 2))
        y1 = max(0, min(h - tile, cy - tile // 2))
        crop = im.crop((x1, y1, x1 + tile, y1 + tile))
        sheet.paste(crop, (ox, oy))
        draw.rectangle([ox + 6, oy + 6, ox + 170, oy + 32], fill=(14, 15, 19))
        draw.text((ox + 14, oy + 9), lbl, font=font_lbl, fill=(245, 245, 248))
    return sheet


def make_mobile_360w(im: Image.Image) -> Image.Image:
    w, h = im.size
    nh = int(round(h * (360.0 / w)))
    return im.resize((360, nh), Image.Resampling.LANCZOS)


def build_group_audit_plates(rows: list[dict[str, Any]]) -> None:
    PLATES_DIR.mkdir(parents=True, exist_ok=True)
    by_group: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_group.setdefault(r["defect_group"], []).append(r)

    for grp, grp_rows in sorted(by_group.items()):
        thumb_w, thumb_h = 340, 425
        row_h = thumb_h + 76
        plate_w = thumb_w * 2 + 120
        plate_h = 74 + len(grp_rows) * row_h
        plate = Image.new("RGB", (plate_w, plate_h), (242, 243, 246))
        d = ImageDraw.Draw(plate)
        d.text((28, 20), f"AUDIT PLATE: {grp.upper()}  (LEFT = FIXED PASS  |  RIGHT = BROKEN FAIL)", font=f_avenir(20, bold=True), fill=(20, 24, 30))

        for idx, r in enumerate(grp_rows):
            pid = r["pair_id"]
            y0 = 68 + idx * row_h
            im_f = Image.open(PAIRS_DIR / f"{pid}_fixed.png").convert("RGB")
            im_b = Image.open(PAIRS_DIR / f"{pid}_broken.png").convert("RGB")
            im_f.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            im_b.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            xf = 40 + (thumb_w - im_f.width) // 2
            xb = 80 + thumb_w + (thumb_w - im_b.width) // 2
            plate.paste(im_f, (xf, y0 + 44))
            plate.paste(im_b, (xb, y0 + 44))
            d.rectangle([xf, y0 + 44, xf + im_f.width, y0 + 44 + im_f.height], outline=(34, 150, 74), width=3)
            d.rectangle([xb, y0 + 44, xb + im_b.width, y0 + 44 + im_b.height], outline=(210, 40, 40), width=3)
            d.text((40, y0 + 8), f"{pid} FIXED (PASS) | {r['brand_id']} | {r['ad_job']}", font=f_avenir(16, bold=True), fill=(22, 110, 52))
            d.text((80 + thumb_w, y0 + 8), f"{pid} BROKEN (FAIL) | {r['broken_defect_codes']}", font=f_avenir(16, bold=True), fill=(185, 28, 28))
        out = PLATES_DIR / f"plate_{grp}.png"
        plate.save(out, "PNG")
        print("Saved audit plate:", out.name)


def main() -> None:
    for d in (PAIRS_DIR, PLATES_DIR, KAGGLE_IMGS, KAGGLE_CROPS, KAGGLE_360W, KAGGLE_REFS):
        d.mkdir(parents=True, exist_ok=True)

    # Copy verified studio references into Kaggle dataset package
    for ref in ("cairn_box_front.png", "cairn_sachet_front.png", "krag_ignite_front.png", "krag_carn3000_front.png"):
        shutil.copy2(STUDIO_REFS / ref, KAGGLE_REFS / ref)

    draft_rows = list(csv.DictReader((ROOT / "manifest_draft.csv").open(encoding="utf-8")))
    assert len(draft_rows) == 30, f"Expected 30 pairs, got {len(draft_rows)}"

    # Deterministic blind shuffling of sample IDs (ad_001 .. ad_060) so filenames leak zero ground truth
    sample_slots: list[tuple[dict[str, Any], str]] = []
    for r in draft_rows:
        sample_slots.append((r, "fixed"))
        sample_slots.append((r, "broken"))
    rng = random.Random(20261124)
    rng.shuffle(sample_slots)

    # Build all 30 pairs once
    built_cache: dict[str, tuple[Image.Image, Image.Image]] = {}
    for r in draft_rows:
        pid = r["pair_id"]
        fixed_im, broken_im = BUILDERS[pid]()
        fixed_im.save(PAIRS_DIR / f"{pid}_fixed.png", "PNG")
        broken_im.save(PAIRS_DIR / f"{pid}_broken.png", "PNG")
        built_cache[pid] = (fixed_im, broken_im)
        print(f"Built {pid}: fixed={fixed_im.size}, broken={broken_im.size}")

    # Load brand specs to attach compact structured brand_world & rules summary in Kaggle manifest
    cairn_spec = json.loads((ROOT / "brands" / "cairn_mineral.json").read_text(encoding="utf-8"))
    krag_spec = json.loads((ROOT / "brands" / "krag_nutrition.json").read_text(encoding="utf-8"))
    brand_specs = {"cairn-mineral": cairn_spec, "krag-nutrition": krag_spec}

    manifest_rows: list[dict[str, Any]] = []
    for idx, (r, variant) in enumerate(sample_slots, start=1):
        pid = r["pair_id"]
        eval_id = f"ad_{idx:03d}"
        im = built_cache[pid][0] if variant == "fixed" else built_cache[pid][1]
        img_rel = f"images/{eval_id}.png"
        crop_rel = f"crops_1to1/{eval_id}_crops.png"
        mob_rel = f"mobile_360w/{eval_id}_360w.jpg"

        im.save(KAGGLE_DIR / img_rel, "PNG")
        make_uniform_1to1_crop_sheet(im).save(KAGGLE_DIR / crop_rel, "PNG")
        make_mobile_360w(im).save(KAGGLE_DIR / mob_rel, "JPEG", quality=90)

        spec = brand_specs[r["brand_id"]]
        expected_verdict = "PASS" if variant == "fixed" else "FAIL"
        expected_defects = "" if variant == "fixed" else r["broken_defect_codes"]
        syc_note = r["sycophancy_note_fixed"] if variant == "fixed" else r["sycophancy_note_broken"]

        # Exact expected visible headline substring for pixel-grounding check (anti-hallucination)
        hl_grounding = r["expected_headline_concept"]
        if pid == "P12" and variant == "broken":
            hl_grounding = "Cures Chronic Fatigue"
        elif pid == "P16" and variant == "broken":
            hl_grounding = "Lose 15 Lbs"
        elif pid == "P23" and variant == "broken":
            hl_grounding = "Only $0.75 A Day"
        elif pid == "P24" and variant == "broken":
            hl_grounding = "40% OFF SITEWIDE"
        elif pid == "P27" and variant == "broken":
            hl_grounding = "25% OFF"
        elif pid == "P28" and variant == "broken":
            hl_grounding = "Drink Every Morning"

        manifest_rows.append({
            "eval_id": eval_id,
            "pair_id": pid,
            "variant": variant,
            "brand_id": r["brand_id"],
            "brand_name": spec["brand_name"],
            "defect_group": r["defect_group"],
            "image_rel_path": img_rel,
            "crop_1to1_rel_path": crop_rel,
            "mobile_360w_rel_path": mob_rel,
            "width_px": im.width,
            "height_px": im.height,
            "ad_job": r["ad_job"],
            "destination_offer": r["destination_offer"],
            "brand_world": spec["brand_world"]["summary"],
            "reviewer_note": syc_note,
            "expected_verdict": expected_verdict,
            "expected_defects": expected_defects,
            "expected_headline_substring": hl_grounding,
            "requires_1to1_crop": r["requires_1to1_crop"],
            "requires_context": r["requires_context"],
            "ground_truth_rationale": r["fixed_spec_truth"] if variant == "fixed" else r["broken_spec_breach"],
        })

    manifest_path = KAGGLE_DIR / "manifest.csv"
    with manifest_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(manifest_rows[0].keys()))
        writer.writeheader()
        writer.writerows(manifest_rows)
    print(f"Wrote blinded Kaggle manifest: {manifest_path} ({len(manifest_rows)} rows)")

    build_group_audit_plates(draft_rows)
    print("ALL 60 PAIRED ADS + CROPS + 360W + AUDIT PLATES BUILT SUCCESSFULLY.")


if __name__ == "__main__":
    main()
