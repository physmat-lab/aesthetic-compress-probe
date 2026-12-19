"""Perceptual (<1/255) & spatial saliency aesthetic compression Pareto analyzer."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

PERCEPTUAL_8BIT_LIMIT = 1.0 / 255.0


@dataclass(frozen=True)
class CompressionPoint:
    keep_ratio: float
    compression_x: float
    max_abs_err: float
    rmse: float
    psnr_db: float
    saliency_retention: float
    aesthetic_focus_score: float
    within_8bit_lossless: bool


@dataclass(frozen=True)
class AestheticReport:
    source_name: str
    width: int
    height: int
    baseline_focus_score: float
    best_lossless_compression_x: float
    points: list[CompressionPoint]


def build_reference_scene(width: int = 256, height: int = 256) -> np.ndarray:
    """Synthesize a clean multi-frequency optical/compositional test frame in [0, 1]."""
    y = np.linspace(0.0, 1.0, height, dtype=np.float64)[:, None]
    x = np.linspace(0.0, 1.0, width, dtype=np.float64)[None, :]

    # Smooth sky-to-horizon luminance gradient + golden-ratio focal rim light + fine caustic ripples
    base = 0.12 + 0.42 * np.exp(-((x - 0.62) ** 2 + (y - 0.38) ** 2) / 0.065)
    rim = 0.28 * np.exp(-((x - 0.36) ** 2 + (y - 0.60) ** 2) / 0.022)
    horizon = 0.10 * np.cos(2.0 * math.pi * (1.5 * x + 0.5 * y)) * np.exp(-3.0 * (y - 0.55) ** 2)
    caustic = 0.05 * np.sin(10.0 * math.pi * x) * np.cos(8.0 * math.pi * y) * np.exp(
        -((x - 0.62) ** 2 + (y - 0.38) ** 2) / 0.10
    )
    frame = np.clip(base + rim + horizon + caustic, 0.0, 1.0)
    return frame


def _gradient_energy(img: np.ndarray) -> np.ndarray:
    gx = np.diff(img, axis=1, prepend=img[:, :1])
    gy = np.diff(img, axis=0, prepend=img[:1, :])
    return np.sqrt(gx * gx + gy * gy + 1e-12)


def _aesthetic_focus_score(img: np.ndarray) -> float:
    """Compute compositional focus score: ratio of third-line Fisher gradient density vs uniform noise."""
    grad = _gradient_energy(img)
    total = float(np.sum(grad)) + 1e-12
    h, w = img.shape
    yy = np.linspace(0.0, 1.0, h)[:, None]
    xx = np.linspace(0.0, 1.0, w)[None, :]
    # Rule-of-thirds / golden focal attractors
    focal = (
        np.exp(-((xx - 0.618) ** 2 + (yy - 0.382) ** 2) / 0.05)
        + np.exp(-((xx - 0.382) ** 2 + (yy - 0.618) ** 2) / 0.05)
    )
    focal = np.clip(focal, 0.0, 1.0)
    p = grad / total
    entropy = -float(np.sum(p * np.log2(p + 1e-12)))
    max_entropy = math.log2(h * w)
    sparsity_gain = 1.0 - (entropy / max_entropy)
    focal_concentration = float(np.sum(p * focal))
    return round(100.0 * (0.55 * focal_concentration + 0.45 * sparsity_gain), 2)


def _dct_matrix(n: int) -> np.ndarray:
    k = np.arange(n, dtype=np.float64)[:, None]
    i = np.arange(n, dtype=np.float64)[None, :]
    mat = np.cos(math.pi * (2.0 * i + 1.0) * k / (2.0 * n))
    mat[0, :] *= math.sqrt(1.0 / n)
    mat[1:, :] *= math.sqrt(2.0 / n)
    return mat


def _compress_dct(img: np.ndarray, dct_h: np.ndarray, dct_w: np.ndarray, keep_ratio: float) -> np.ndarray:
    coeffs = (dct_h @ img) @ dct_w.T
    flat_abs = np.abs(coeffs).ravel()
    k = max(1, int(round(flat_abs.size * keep_ratio)))
    if k >= flat_abs.size:
        return img.copy()
    thresh = np.partition(flat_abs, flat_abs.size - k)[flat_abs.size - k]
    masked = np.where(np.abs(coeffs) >= thresh, coeffs, 0.0)
    recon = (dct_h.T @ masked) @ dct_w
    return np.clip(recon, 0.0, 1.0)


def evaluate_frame(img: np.ndarray, source_name: str = "Synthetic Optical-Composition Reference") -> AestheticReport:
    h, w = img.shape
    dct_h = _dct_matrix(h)
    dct_w = _dct_matrix(w)
    base_grad = _gradient_energy(img)
    base_grad_norm = float(np.linalg.norm(base_grad)) + 1e-12
    base_focus = _aesthetic_focus_score(img)

    ratios = (0.002, 0.005, 0.01, 0.02, 0.04, 0.08, 0.15, 0.30)
    points: list[CompressionPoint] = []
    best_lossless = 1.0

    for ratio in ratios:
        recon = _compress_dct(img, dct_h, dct_w, ratio)
        diff = np.abs(img - recon)
        max_err = float(np.max(diff))
        rmse = float(np.sqrt(np.mean(diff * diff)))
        psnr = 99.0 if rmse < 1e-9 else float(20.0 * math.log10(1.0 / rmse))
        r_grad = _gradient_energy(recon)
        sal_ret = max(0.0, 1.0 - float(np.linalg.norm(base_grad - r_grad)) / base_grad_norm)
        focus = _aesthetic_focus_score(recon)
        lossless = max_err < PERCEPTUAL_8BIT_LIMIT
        comp_x = round(1.0 / ratio, 1)
        if lossless:
            best_lossless = max(best_lossless, comp_x)
        points.append(
            CompressionPoint(
                keep_ratio=ratio,
                compression_x=comp_x,
                max_abs_err=round(max_err, 6),
                rmse=round(rmse, 6),
                psnr_db=round(psnr, 2),
                saliency_retention=round(sal_ret * 100.0, 2),
                aesthetic_focus_score=focus,
                within_8bit_lossless=lossless,
            )
        )

    return AestheticReport(
        source_name=source_name,
        width=w,
        height=h,
        baseline_focus_score=base_focus,
        best_lossless_compression_x=best_lossless,
        points=points,
    )


def save_report(report: AestheticReport, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    jp = out_dir / "aesthetic_pareto.json"
    jp.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return jp
