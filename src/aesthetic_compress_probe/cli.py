"""CLI entry point for aesthetic-compress-probe."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from aesthetic_compress_probe.core import build_reference_scene, evaluate_frame, save_report
from aesthetic_compress_probe.plot import render_pareto_chart


def _load_image_gray(path: Path) -> np.ndarray:
    import matplotlib.image as mpimg

    arr = mpimg.imread(path).astype(np.float64)
    if arr.max() > 1.0:
        arr = arr / 255.0
    if arr.ndim == 3:
        arr = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    # Resize / crop to max 256x256 for fast exact DCT
    h, w = arr.shape
    step_h = max(1, h // 256)
    step_w = max(1, w // 256)
    return np.clip(arr[::step_h, ::step_w][:256, :256], 0.0, 1.0)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aesthetic-compress-probe",
        description="Benchmark perceptual (<1/255) and aesthetic saliency compression Pareto frontiers.",
    )
    parser.add_argument("--image", help="Optional input PNG/JPG path. Uses synthetic reference when omitted.")
    parser.add_argument("--out", default="out", help="Output directory (default: out).")
    args = parser.parse_args(argv)

    if args.image:
        p = Path(args.image)
        frame = _load_image_gray(p)
        name = p.name
    else:
        frame = build_reference_scene(256, 256)
        name = "Synthetic Optical-Composition Reference"

    report = evaluate_frame(frame, source_name=name)
    out_dir = Path(args.out)
    jp = save_report(report, out_dir)
    cp = render_pareto_chart(report, out_dir / "aesthetic_pareto.png")
    print(f"[aesthetic-compress-probe] Best <1/255 lossless compression: {report.best_lossless_compression_x}x")
    print(f"[aesthetic-compress-probe] Wrote {jp} and {cp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
