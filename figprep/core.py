"""Core image preflight, millimeter-exact resampling, CVD simulation, and multi-panel composer."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .journals import get_journal

MM_PER_INCH = 25.4

# Machado, Oliveira & Fernandes (2009) physiologically based CVD simulation matrices (severity=1.0)
CVD_MATRICES = {
    "deuteranopia": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501,  0.047413],
        [-0.011820, 0.042940, 0.968881],
    ], dtype=float),
    "protanopia": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281,  0.099216],
        [-0.003882, -0.048116, 1.051998],
    ], dtype=float),
    "tritanopia": np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809,  0.147602],
        [0.004733,  0.691367,  0.303900],
    ], dtype=float),
}


@dataclass
class PreflightItem:
    check: str
    status: str  # "PASS" | "WARN" | "FAIL"
    detail: str


@dataclass
class PreflightReport:
    file: str
    journal: str
    layout: str
    width_px: int
    height_px: int
    dpi_x: float
    dpi_y: float
    width_mm: float
    height_mm: float
    color_mode: str
    file_size_mb: float
    items: list[PreflightItem] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(i.status != "FAIL" for i in self.items)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["passed"] = self.passed
        return d


def _flatten_to_rgb(img: Image.Image) -> Image.Image:
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return img.convert("RGB")


def check_figure(
    path: Path | str,
    journal: str = "nature",
    layout: str = "single",
) -> PreflightReport:
    """Inspect a figure against official publisher width (mm), DPI, color mode, and size rules."""
    p = Path(path)
    spec = get_journal(journal)
    target_mm = spec.single_col_mm if layout == "single" else spec.double_col_mm
    file_mb = p.stat().st_size / (1024 * 1024)

    with Image.open(p) as im:
        w_px, h_px = im.size
        dpi_info = im.info.get("dpi")
        if dpi_info and dpi_info[0] > 0 and dpi_info[1] > 0:
            dpi_x, dpi_y = float(dpi_info[0]), float(dpi_info[1])
            has_dpi = True
        else:
            dpi_x, dpi_y = 72.0, 72.0
            has_dpi = False
        mode = im.mode

    w_mm = (w_px / dpi_x) * MM_PER_INCH
    h_mm = (h_px / dpi_y) * MM_PER_INCH

    items: list[PreflightItem] = []

    # 1. DPI Check
    if not has_dpi:
        items.append(PreflightItem("DPI Metadata", "WARN", f"No embedded DPI metadata (assumed 72 DPI). Target >= {spec.min_dpi_photo} DPI."))
    elif min(dpi_x, dpi_y) < spec.min_dpi_photo:
        items.append(PreflightItem("Resolution (DPI)", "FAIL", f"{dpi_x:.0f} DPI is below {spec.name} minimum ({spec.min_dpi_photo} DPI)."))
    elif min(dpi_x, dpi_y) < spec.min_dpi_lineart:
        items.append(PreflightItem("Resolution (DPI)", "WARN", f"{dpi_x:.0f} DPI passes photos ({spec.min_dpi_photo}), but line art prefers {spec.min_dpi_lineart} DPI."))
    else:
        items.append(PreflightItem("Resolution (DPI)", "PASS", f"{dpi_x:.0f} DPI meets {spec.name} line-art & photo standards."))

    # 2. Physical Width Check (mm)
    min_px_for_target = int(round((target_mm / MM_PER_INCH) * spec.min_dpi_photo))
    if w_px < min_px_for_target:
        items.append(PreflightItem("Pixel Width", "FAIL", f"{w_px} px is too narrow for {layout}-column ({target_mm} mm @ {spec.min_dpi_photo} DPI requires >= {min_px_for_target} px)."))
    else:
        items.append(PreflightItem("Pixel Width", "PASS", f"{w_px} px is sufficient for {layout}-column ({target_mm} mm) at {spec.min_dpi_photo} DPI."))

    if h_mm > spec.max_height_mm:
        items.append(PreflightItem("Height Limit", "WARN", f"Physical height {h_mm:.1f} mm exceeds {spec.name} max ({spec.max_height_mm} mm)."))
    else:
        items.append(PreflightItem("Height Limit", "PASS", f"Physical height {h_mm:.1f} mm is within {spec.max_height_mm} mm."))

    # 3. Transparency / Alpha Check
    if "A" in mode:
        items.append(PreflightItem("Alpha Channel", "WARN", f"Image uses {mode} transparency; journals recommend flattened RGB/CMYK on white background."))
    else:
        items.append(PreflightItem("Color Mode", "PASS", f"Flattened {mode} mode (no alpha transparency artifacts)."))

    # 4. File Size Check
    if file_mb > spec.max_file_mb:
        items.append(PreflightItem("File Size", "FAIL", f"{file_mb:.2f} MB exceeds {spec.max_file_mb} MB submission limit."))
    else:
        items.append(PreflightItem("File Size", "PASS", f"{file_mb:.2f} MB is within {spec.max_file_mb} MB limit."))

    return PreflightReport(
        file=p.name,
        journal=spec.name,
        layout=layout,
        width_px=w_px,
        height_px=h_px,
        dpi_x=round(dpi_x, 1),
        dpi_y=round(dpi_y, 1),
        width_mm=round(w_mm, 2),
        height_mm=round(h_mm, 2),
        color_mode=mode,
        file_size_mb=round(file_mb, 3),
        items=items,
    )


def format_figure(
    in_path: Path | str,
    out_path: Path | str,
    journal: str = "nature",
    layout: str = "single",
    dpi: int = 600,
) -> Path:
    """Resize a figure to exact journal millimeter width at target DPI and embed DPI metadata."""
    spec = get_journal(journal)
    target_mm = spec.single_col_mm if layout == "single" else spec.double_col_mm
    target_w_px = int(round((target_mm / MM_PER_INCH) * dpi))

    with Image.open(in_path) as im:
        rgb = _flatten_to_rgb(im)
        aspect = rgb.height / max(1, rgb.width)
        target_h_px = max(1, int(round(target_w_px * aspect)))
        resized = rgb.resize((target_w_px, target_h_px), Image.Resampling.LANCZOS)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    ext = out.suffix.lower()
    if ext in (".tif", ".tiff"):
        resized.save(out, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    elif ext == ".pdf":
        resized.save(out, format="PDF", resolution=float(dpi))
    else:
        resized.save(out, format="PNG", dpi=(dpi, dpi), optimize=True)
    return out


def simulate_colorblind(img: Image.Image, mode: str = "deuteranopia") -> Image.Image:
    """Simulate color-vision deficiency (deuteranopia, protanopia, tritanopia) or grayscale print."""
    rgb = _flatten_to_rgb(img)
    arr = np.asarray(rgb, dtype=float) / 255.0

    if mode == "grayscale":
        lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
        out = np.stack([lum, lum, lum], axis=-1)
    elif mode in CVD_MATRICES:
        mat = CVD_MATRICES[mode]
        out = np.einsum("ij,hwj->hwi", mat, arr)
    else:
        raise ValueError(f"Unknown simulation mode '{mode}'.")

    out_u8 = np.clip(out * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out_u8, mode="RGB")


def create_colorblind_sheet(in_path: Path | str, out_path: Path | str) -> Path:
    """Generate a 2x2 accessibility verification sheet (Normal, Deuteranopia, Protanopia, Grayscale)."""
    with Image.open(in_path) as im:
        base = _flatten_to_rgb(im)
        # Keep preview sheet crisp and compact (max 700px wide per tile)
        if base.width > 700:
            scale = 700 / base.width
            base = base.resize((700, max(1, int(base.height * scale))), Image.Resampling.LANCZOS)

    tiles = [
        ("Normal Vision", base),
        ("Deuteranopia (Red-Green)", simulate_colorblind(base, "deuteranopia")),
        ("Protanopia (Red-Blind)", simulate_colorblind(base, "protanopia")),
        ("Grayscale Print Check", simulate_colorblind(base, "grayscale")),
    ]

    pad = 16
    hdr = 28
    tw, th = base.width, base.height
    sheet = Image.new("RGB", (tw * 2 + pad * 3, (th + hdr) * 2 + pad * 3), (245, 247, 250))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for idx, (label, tile) in enumerate(tiles):
        r, c = divmod(idx, 2)
        x = pad + c * (tw + pad)
        y = pad + r * (th + hdr + pad)
        draw.text((x + 4, y + 6), label, fill=(15, 23, 42), font=font)
        sheet.paste(tile, (x, y + hdr))

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, format="PNG", optimize=True)
    return out


def compose_panels(
    paths: list[Path | str],
    out_path: Path | str,
    labels: list[str] | None = None,
    cols: int = 2,
    journal: str = "nature",
    layout: str = "double",
    dpi: int = 300,
) -> Path:
    """Compose multiple sub-figures into an aligned multi-panel journal figure with A, B, C labels."""
    if not paths:
        raise ValueError("At least one input image path is required.")
    spec = get_journal(journal)
    target_mm = spec.single_col_mm if layout == "single" else spec.double_col_mm
    total_w = int(round((target_mm / MM_PER_INCH) * dpi))

    gap = max(12, int(total_w * 0.015))
    cols = max(1, min(cols, len(paths)))
    rows = (len(paths) + cols - 1) // cols
    cell_w = (total_w - gap * (cols + 1)) // cols

    imgs = []
    for p in paths:
        with Image.open(p) as im:
            rgb = _flatten_to_rgb(im)
            ch = max(1, int(round(cell_w * (rgb.height / max(1, rgb.width)))))
            imgs.append(rgb.resize((cell_w, ch), Image.Resampling.LANCZOS))

    row_heights = []
    for r in range(rows):
        slice_imgs = imgs[r * cols : (r + 1) * cols]
        row_heights.append(max(im.height for im in slice_imgs))

    total_h = sum(row_heights) + gap * (rows + 1)
    canvas = Image.new("RGB", (total_w, total_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    lbls = labels if labels else [chr(65 + i) for i in range(len(imgs))]

    y_cursor = gap
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            if idx >= len(imgs):
                break
            x = gap + c * (cell_w + gap)
            canvas.paste(imgs[idx], (x, y_cursor))
            if idx < len(lbls):
                # Clean white badge behind panel label (A, B, C...)
                draw.rectangle([x + 6, y_cursor + 6, x + 28, y_cursor + 26], fill=(255, 255, 255))
                draw.text((x + 12, y_cursor + 10), lbls[idx], fill=(0, 0, 0), font=font)
        y_cursor += row_heights[r] + gap

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".tif", ".tiff"):
        canvas.save(out, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    else:
        canvas.save(out, format="PNG", dpi=(dpi, dpi), optimize=True)
    return out
