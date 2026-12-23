"""Command-line interface for figprep."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from .journals import JOURNALS
from .core import check_figure, format_figure, create_colorblind_sheet, compose_panels


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="figprep",
        description="figprep — Journal Figure Preflight, Colorblind Simulator & Publication Formatter",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    j_choices = sorted(JOURNALS.keys())

    p_chk = sub.add_parser("check", help="Run a journal preflight check on a figure")
    p_chk.add_argument("file", type=Path)
    p_chk.add_argument("--journal", choices=j_choices, default="nature")
    p_chk.add_argument("--layout", choices=["single", "double"], default="single")

    p_fmt = sub.add_parser("format", help="Resize & format a figure to exact journal mm and DPI")
    p_fmt.add_argument("file", type=Path)
    p_fmt.add_argument("--journal", choices=j_choices, default="nature")
    p_fmt.add_argument("--layout", choices=["single", "double"], default="single")
    p_fmt.add_argument("--dpi", type=int, default=600)
    p_fmt.add_argument("--out", type=Path, required=True)

    p_cb = sub.add_parser("colorblind", help="Generate a 2x2 colorblind & grayscale print verification sheet")
    p_cb.add_argument("file", type=Path)
    p_cb.add_argument("--out", type=Path, required=True)

    p_pan = sub.add_parser("panel", help="Compose multiple images into a labeled multi-panel journal figure")
    p_pan.add_argument("files", type=Path, nargs="+")
    p_pan.add_argument("--labels", type=str, default=None, help="Comma-separated labels, e.g. A,B,C,D")
    p_pan.add_argument("--cols", type=int, default=2)
    p_pan.add_argument("--journal", choices=j_choices, default="nature")
    p_pan.add_argument("--layout", choices=["single", "double"], default="double")
    p_pan.add_argument("--dpi", type=int, default=300)
    p_pan.add_argument("--out", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.command == "check":
        rep = check_figure(args.file, journal=args.journal, layout=args.layout)
        print(json.dumps(rep.to_dict(), indent=2))
        return 0 if rep.passed else 1
    if args.command == "format":
        out = format_figure(args.file, args.out, journal=args.journal, layout=args.layout, dpi=args.dpi)
        print(f"Formatted figure saved to {out}")
        return 0
    if args.command == "colorblind":
        out = create_colorblind_sheet(args.file, args.out)
        print(f"Colorblind verification sheet saved to {out}")
        return 0
    if args.command == "panel":
        lbls = [s.strip() for s in args.labels.split(",")] if args.labels else None
        out = compose_panels(args.files, args.out, labels=lbls, cols=args.cols, journal=args.journal, layout=args.layout, dpi=args.dpi)
        print(f"Multi-panel figure saved to {out}")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
