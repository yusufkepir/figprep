"""Official artwork width (mm) and DPI specifications for major academic publishers."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class JournalSpec:
    id: str
    name: str
    single_col_mm: float
    double_col_mm: float
    max_height_mm: float
    min_dpi_photo: int
    min_dpi_lineart: int
    preferred_formats: tuple[str, ...]
    max_file_mb: float


JOURNALS: dict[str, JournalSpec] = {
    "nature": JournalSpec(
        id="nature",
        name="Nature Portfolio",
        single_col_mm=89.0,
        double_col_mm=183.0,
        max_height_mm=247.0,
        min_dpi_photo=300,
        min_dpi_lineart=600,
        preferred_formats=("TIFF", "PDF", "EPS", "PNG"),
        max_file_mb=10.0,
    ),
    "elsevier": JournalSpec(
        id="elsevier",
        name="Elsevier (ScienceDirect)",
        single_col_mm=90.0,
        double_col_mm=190.0,
        max_height_mm=240.0,
        min_dpi_photo=300,
        min_dpi_lineart=500,
        preferred_formats=("TIFF", "EPS", "PDF", "PNG"),
        max_file_mb=10.0,
    ),
    "ieee": JournalSpec(
        id="ieee",
        name="IEEE Transactions",
        single_col_mm=88.9,
        double_col_mm=181.9,
        max_height_mm=228.6,
        min_dpi_photo=300,
        min_dpi_lineart=600,
        preferred_formats=("TIFF", "EPS", "PDF", "PNG"),
        max_file_mb=10.0,
    ),
    "acs": JournalSpec(
        id="acs",
        name="American Chemical Society (ACS)",
        single_col_mm=82.5,
        double_col_mm=177.8,
        max_height_mm=240.0,
        min_dpi_photo=300,
        min_dpi_lineart=600,
        preferred_formats=("TIFF", "EPS", "PDF", "PNG"),
        max_file_mb=10.0,
    ),
    "springer": JournalSpec(
        id="springer",
        name="Springer Nature",
        single_col_mm=84.0,
        double_col_mm=174.0,
        max_height_mm=234.0,
        min_dpi_photo=300,
        min_dpi_lineart=600,
        preferred_formats=("TIFF", "EPS", "PDF", "PNG"),
        max_file_mb=10.0,
    ),
    "science": JournalSpec(
        id="science",
        name="Science (AAAS)",
        single_col_mm=55.0,
        double_col_mm=120.0,
        max_height_mm=225.0,
        min_dpi_photo=300,
        min_dpi_lineart=600,
        preferred_formats=("PDF", "EPS", "TIFF", "PNG"),
        max_file_mb=10.0,
    ),
}


def get_journal(name: str) -> JournalSpec:
    key = name.strip().lower()
    if key not in JOURNALS:
        valid = ", ".join(sorted(JOURNALS.keys()))
        raise ValueError(f"Unknown journal '{name}'. Supported: {valid}")
    return JOURNALS[key]
