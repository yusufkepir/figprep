"""Strict automated verification suite for figprep (pixel mm math, DPI metadata, LZW TIFF, CVD & panels)."""
from pathlib import Path
import sys
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from figprep import check_figure, format_figure, create_colorblind_sheet, compose_panels
from figprep.cli import main as cli_main


def _make_sample_png(path: Path, size=(1200, 800), color=(220, 40, 40), dpi=None):
    im = Image.new("RGBA", size, (*color, 255))
    if dpi:
        im.save(path, format="PNG", dpi=(dpi, dpi))
    else:
        im.save(path, format="PNG")


def test_preflight_and_exact_millimeter_tiff_format():
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        raw = tdir / "raw_72dpi.png"
        _make_sample_png(raw, size=(600, 400), dpi=72)

        # Should fail Nature single-column minimum width & DPI
        rep_fail = check_figure(raw, journal="nature", layout="single")
        assert not rep_fail.passed

        # Format to Nature single column (89 mm) at 600 DPI LZW TIFF
        out_tif = tdir / "fig1_nature.tiff"
        format_figure(raw, out_tif, journal="nature", layout="single", dpi=600)
        assert out_tif.exists()

        # Read back real TIFF headers & verify exact pixel width + embedded DPI + LZW compression
        with Image.open(out_tif) as im:
            expected_w = int(round((89.0 / 25.4) * 600))  # 2102 px
            assert im.width == expected_w
            assert im.mode == "RGB"  # alpha flattened
            assert round(im.info["dpi"][0]) == 600
            assert im.info.get("compression") == "tiff_lzw"

        # Now preflight check on the formatted TIFF must PASS 100%!
        rep_pass = check_figure(out_tif, journal="nature", layout="single")
        assert rep_pass.passed


def test_colorblind_sheet_and_multipanel_cli():
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        a = tdir / "a.png"
        b = tdir / "b.png"
        _make_sample_png(a, size=(800, 600), color=(220, 38, 38), dpi=300)
        _make_sample_png(b, size=(800, 600), color=(22, 163, 74), dpi=300)

        cb_out = tdir / "cb_sheet.png"
        assert cli_main(["colorblind", str(a), "--out", str(cb_out)]) == 0
        assert cb_out.exists()

        pan_out = tdir / "panel_ab.png"
        assert cli_main(["panel", str(a), str(b), "--labels", "A,B", "--journal", "elsevier", "--layout", "double", "--dpi", "300", "--out", str(pan_out)]) == 0
        with Image.open(pan_out) as im:
            expected_w = int(round((190.0 / 25.4) * 300))  # 2244 px
            assert im.width == expected_w
            assert round(im.info["dpi"][0]) == 300


if __name__ == "__main__":
    test_preflight_and_exact_millimeter_tiff_format()
    test_colorblind_sheet_and_multipanel_cli()
    print("ALL FIGPREP TESTS PASSED")
